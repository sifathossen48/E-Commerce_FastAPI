from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.product import Product


class ProductRepository:
    """Data-access layer for Product persistence and catalog filtering."""

    @classmethod
    def get_by_id(cls, db: Session, product_id: int) -> Product | None:
        """Fetch a product by primary key with its category relation loaded."""
        stmt = (
            select(Product)
            .options(selectinload(Product.category_rel))
            .where(Product.id == product_id)
        )
        return db.scalar(stmt)

    @classmethod
    def list_categories(cls, db: Session, *, active_only: bool = True) -> list[str]:
        """Return sorted distinct product category names."""
        stmt = select(Product.category).distinct()
        if active_only:
            stmt = stmt.where(Product.is_active.is_(True))
        stmt = stmt.order_by(Product.category.asc())
        return list(db.scalars(stmt).all())

    @classmethod
    def list_products(
        cls,
        db: Session,
        *,
        search: str | None = None,
        category_id: int | None = None,
        category: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        active_only: bool = True,
        sort_by: str = "newest",
        skip: int = 0,
        limit: int = 50,
    ) -> tuple[list[Product], int]:
        """Filter, sort, and paginate products along with total match count."""
        filters = []
        if active_only:
            filters.append(Product.is_active.is_(True))
        if search:
            pattern = f"%{search.strip().lower()}%"
            filters.append(
                or_(
                    func.lower(Product.name).like(pattern),
                    func.lower(Product.category).like(pattern),
                )
            )
        if category_id is not None:
            filters.append(Product.category_id == category_id)
        if category:
            filters.append(func.lower(Product.category) == category.strip().lower())
        if min_price is not None:
            filters.append(Product.price >= min_price)
        if max_price is not None:
            filters.append(Product.price <= max_price)

        total = db.scalar(select(func.count(Product.id)).where(*filters)) or 0

        order_clause = {
            "newest": Product.id.desc(),
            "price_asc": Product.price.asc(),
            "price_desc": Product.price.desc(),
            "name_asc": Product.name.asc(),
        }.get(sort_by, Product.id.desc())

        stmt = (
            select(Product)
            .options(selectinload(Product.category_rel))
            .where(*filters)
            .order_by(order_clause, Product.id.desc())
            .offset(skip)
            .limit(limit)
        )
        products = list(db.scalars(stmt).all())
        return products, total

    @classmethod
    def create(
        cls,
        db: Session,
        *,
        name: str,
        category_id: int | None,
        category: str,
        price: float,
        image: str | None,
        description: str | None,
        stock: int,
        is_active: bool,
        created_by: int | None,
    ) -> Product:
        """Persist a new product record."""
        product = Product(
            name=name.strip(),
            category_id=category_id,
            category=category.strip(),
            price=round(price, 2),
            image=image.strip() if image else None,
            description=description.strip() if description else None,
            stock=stock,
            is_active=is_active,
            created_by=created_by,
        )
        db.add(product)
        db.commit()
        return cls.get_by_id(db, product.id) or product

    @classmethod
    def update(
        cls,
        db: Session,
        product: Product,
        *,
        name: str | None = None,
        category_id: int | None = None,
        category: str | None = None,
        price: float | None = None,
        image: str | None = None,
        description: str | None = None,
        stock: int | None = None,
        is_active: bool | None = None,
    ) -> Product:
        """Apply partial updates to a product record."""
        if name is not None:
            product.name = name.strip()
        if category_id is not None:
            product.category_id = category_id
        if category is not None:
            product.category = category.strip()
        if price is not None:
            product.price = round(price, 2)
        if image is not None:
            product.image = image.strip() or None
        if description is not None:
            product.description = description.strip() or None
        if stock is not None:
            product.stock = stock
        if is_active is not None:
            product.is_active = is_active
        db.add(product)
        db.commit()
        return cls.get_by_id(db, product.id) or product

    @classmethod
    def delete(cls, db: Session, product: Product) -> None:
        """Delete a product record."""
        db.delete(product)
        db.commit()

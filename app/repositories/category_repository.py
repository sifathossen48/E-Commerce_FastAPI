import re

from sqlalchemy import func, or_, select, update
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.product import Product


class CategoryRepository:
    """Data-access layer for Category persistence and product counts."""

    @staticmethod
    def slugify(name: str) -> str:
        """Convert a category name into a URL-friendly lowercase slug."""
        cleaned = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
        return cleaned or "category"

    @classmethod
    def get_by_id(cls, db: Session, category_id: int) -> Category | None:
        """Fetch a category by primary key."""
        return db.get(Category, category_id)

    @classmethod
    def get_by_name(cls, db: Session, name: str) -> Category | None:
        """Fetch a category by case-insensitive name."""
        stmt = select(Category).where(func.lower(Category.name) == name.strip().lower())
        return db.scalar(stmt)

    @classmethod
    def get_by_slug(cls, db: Session, slug: str) -> Category | None:
        """Fetch a category by slug."""
        stmt = select(Category).where(Category.slug == slug)
        return db.scalar(stmt)

    @classmethod
    def get_product_count(cls, db: Session, category_id: int) -> int:
        """Count products linked to a category."""
        return (
            db.scalar(
                select(func.count(Product.id)).where(Product.category_id == category_id)
            )
            or 0
        )

    @classmethod
    def list_categories(
        cls,
        db: Session,
        *,
        search: str | None = None,
        active_only: bool = True,
        skip: int = 0,
        limit: int = 50,
    ) -> tuple[list[tuple[Category, int]], int]:
        """Return filtered categories with linked product counts."""
        filters = []
        if active_only:
            filters.append(Category.is_active.is_(True))
        if search:
            pattern = f"%{search.strip().lower()}%"
            filters.append(
                or_(
                    func.lower(Category.name).like(pattern),
                    func.lower(Category.slug).like(pattern),
                )
            )

        total = db.scalar(select(func.count(Category.id)).where(*filters)) or 0

        stmt = (
            select(Category, func.count(Product.id))
            .outerjoin(Product, Product.category_id == Category.id)
            .where(*filters)
            .group_by(Category.id)
            .order_by(Category.name.asc())
            .offset(skip)
            .limit(limit)
        )
        rows = [(cat, count) for cat, count in db.execute(stmt).all()]
        return rows, total

    @classmethod
    def create(
        cls,
        db: Session,
        *,
        name: str,
        description: str | None,
        is_active: bool,
        created_by: int | None,
    ) -> Category:
        """Persist a new category record."""
        clean_name = name.strip()
        category = Category(
            name=clean_name,
            slug=cls.slugify(clean_name),
            description=description.strip() if description else None,
            is_active=is_active,
            created_by=created_by,
        )
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    @classmethod
    def update(
        cls,
        db: Session,
        category: Category,
        *,
        name: str | None = None,
        description: str | None = None,
        is_active: bool | None = None,
    ) -> Category:
        """Update category fields and synchronize linked products' category name."""
        if name is not None:
            clean_name = name.strip()
            category.name = clean_name
            category.slug = cls.slugify(clean_name)
            db.execute(
                update(Product)
                .where(Product.category_id == category.id)
                .values(category=clean_name)
            )
        if description is not None:
            category.description = description.strip() or None
        if is_active is not None:
            category.is_active = is_active
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    @classmethod
    def delete(cls, db: Session, category: Category) -> None:
        """Delete a category record (linked products get category_id=NULL)."""
        db.execute(
            update(Product)
            .where(Product.category_id == category.id)
            .values(category_id=None)
        )
        db.delete(category)
        db.commit()

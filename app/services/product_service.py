from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.category_repository import CategoryRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.auth import MessageResponse
from app.schemas.product import (
    CategoryListResponse,
    ImageUploadResponse,
    ProductCreate,
    ProductItem,
    ProductListResponse,
    ProductSingleResponse,
    ProductUpdate,
)

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
PRODUCT_UPLOAD_DIR = Path("uploads/products")


class ProductService:
    """Business logic for product catalog management and filtering."""

    @staticmethod
    def _resolve_category(
        db: Session,
        *,
        category_id: int | None,
        category_name: str | None,
        actor_id: int | None,
    ) -> tuple[int, str]:
        """Resolve a Category record by ID or name and return (category_id, category_name)."""
        if category_id is not None:
            cat = CategoryRepository.get_by_id(db, category_id)
            if cat is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Category not found.",
                )
            if not cat.is_active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Selected category is inactive.",
                )
            return cat.id, cat.name

        assert category_name is not None
        cat = CategoryRepository.get_by_name(db, category_name)
        if cat is None:
            cat = CategoryRepository.create(
                db,
                name=category_name,
                description=None,
                is_active=True,
                created_by=actor_id,
            )
        return cat.id, cat.name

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
        include_inactive: bool = False,
        sort_by: str = "newest",
        skip: int = 0,
        limit: int = 50,
    ) -> ProductListResponse:
        """Return filtered products matching search, category, and price range."""
        if (
            min_price is not None
            and max_price is not None
            and min_price > max_price
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="min_price cannot be greater than max_price.",
            )

        products, total = ProductRepository.list_products(
            db,
            search=search,
            category_id=category_id,
            category=category,
            min_price=min_price,
            max_price=max_price,
            active_only=not include_inactive,
            sort_by=sort_by,
            skip=skip,
            limit=limit,
        )
        return ProductListResponse(
            total=total,
            products=[ProductItem.model_validate(p) for p in products],
        )

    @classmethod
    def list_categories(cls, db: Session) -> CategoryListResponse:
        """Return distinct active product category names."""
        categories = ProductRepository.list_categories(db, active_only=True)
        return CategoryListResponse(categories=categories)

    @classmethod
    def get_product(cls, db: Session, product_id: int) -> ProductSingleResponse:
        """Fetch a single product by ID or raise 404."""
        product = ProductRepository.get_by_id(db, product_id)
        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found.",
            )
        return ProductSingleResponse(
            message="Product retrieved successfully.",
            product=ProductItem.model_validate(product),
        )

    @classmethod
    def create_product(
        cls,
        db: Session,
        payload: ProductCreate,
        admin_user: User,
    ) -> ProductSingleResponse:
        """Create a new product linked to a Category (admin only)."""
        resolved_cat_id, resolved_cat_name = cls._resolve_category(
            db,
            category_id=payload.category_id,
            category_name=payload.category,
            actor_id=admin_user.id,
        )
        product = ProductRepository.create(
            db,
            name=payload.name,
            category_id=resolved_cat_id,
            category=resolved_cat_name,
            price=payload.price,
            image=payload.image,
            description=payload.description,
            stock=payload.stock,
            is_active=payload.is_active,
            created_by=admin_user.id,
        )
        return ProductSingleResponse(
            status_code=status.HTTP_201_CREATED,
            message="Product created successfully.",
            product=ProductItem.model_validate(product),
        )

    @classmethod
    def update_product(
        cls,
        db: Session,
        product_id: int,
        payload: ProductUpdate,
        admin_user: User | None = None,
    ) -> ProductSingleResponse:
        """Update an existing product (admin only)."""
        product = ProductRepository.get_by_id(db, product_id)
        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found.",
            )

        resolved_cat_id: int | None = None
        resolved_cat_name: str | None = None
        if payload.category_id is not None or payload.category is not None:
            resolved_cat_id, resolved_cat_name = cls._resolve_category(
                db,
                category_id=payload.category_id,
                category_name=payload.category,
                actor_id=admin_user.id if admin_user else None,
            )

        updated = ProductRepository.update(
            db,
            product,
            name=payload.name,
            category_id=resolved_cat_id,
            category=resolved_cat_name,
            price=payload.price,
            image=payload.image,
            description=payload.description,
            stock=payload.stock,
            is_active=payload.is_active,
        )
        return ProductSingleResponse(
            message="Product updated successfully.",
            product=ProductItem.model_validate(updated),
        )

    @classmethod
    def delete_product(cls, db: Session, product_id: int) -> MessageResponse:
        """Delete a product (admin only)."""
        product = ProductRepository.get_by_id(db, product_id)
        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found.",
            )
        ProductRepository.delete(db, product)
        return MessageResponse(message="Product deleted successfully.")

    @classmethod
    async def upload_image(
        cls,
        file: UploadFile,
        upload_dir: Path | None = None,
    ) -> ImageUploadResponse:
        """Validate and save a product image upload, returning its public URL."""
        target_dir = upload_dir or PRODUCT_UPLOAD_DIR
        suffix = Path(file.filename or "").suffix.lower()
        if suffix not in ALLOWED_IMAGE_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Unsupported image format. Allowed: "
                    + ", ".join(sorted(ALLOWED_IMAGE_EXTENSIONS))
                ),
            )

        content = await file.read()
        if not content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded image file is empty.",
            )

        target_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{uuid4().hex}{suffix}"
        target_path = target_dir / filename
        target_path.write_bytes(content)

        return ImageUploadResponse(image_url=f"/uploads/products/{filename}")

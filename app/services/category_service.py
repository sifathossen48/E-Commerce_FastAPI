from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.user import User
from app.repositories.category_repository import CategoryRepository
from app.schemas.auth import MessageResponse
from app.schemas.category import (
    CategoryCreate,
    CategoryDetailListResponse,
    CategoryItem,
    CategorySingleResponse,
    CategoryUpdate,
)


class CategoryService:
    """Business logic for admin category creation and catalog category queries."""

    @staticmethod
    def _to_item(category: Category, product_count: int) -> CategoryItem:
        return CategoryItem(
            id=category.id,
            name=category.name,
            slug=category.slug,
            description=category.description,
            is_active=category.is_active,
            created_by=category.created_by,
            product_count=product_count,
            created_at=category.created_at,
            updated_at=category.updated_at,
        )

    @classmethod
    def list_categories(
        cls,
        db: Session,
        *,
        search: str | None = None,
        include_inactive: bool = False,
        skip: int = 0,
        limit: int = 50,
    ) -> CategoryDetailListResponse:
        """Return categories with linked product counts."""
        rows, total = CategoryRepository.list_categories(
            db,
            search=search,
            active_only=not include_inactive,
            skip=skip,
            limit=limit,
        )
        return CategoryDetailListResponse(
            total=total,
            categories=[cls._to_item(cat, count) for cat, count in rows],
        )

    @classmethod
    def get_category(cls, db: Session, category_id: int) -> CategorySingleResponse:
        """Fetch a single category by ID with product count."""
        category = CategoryRepository.get_by_id(db, category_id)
        if category is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found.",
            )
        count = CategoryRepository.get_product_count(db, category.id)
        return CategorySingleResponse(
            message="Category retrieved successfully.",
            category=cls._to_item(category, count),
        )

    @classmethod
    def create_category(
        cls,
        db: Session,
        payload: CategoryCreate,
        admin_user: User,
    ) -> CategorySingleResponse:
        """Create a new product category (admin only)."""
        existing = CategoryRepository.get_by_name(db, payload.name)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A category with this name already exists.",
            )
        slug = CategoryRepository.slugify(payload.name)
        if CategoryRepository.get_by_slug(db, slug) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A category with this slug already exists.",
            )

        category = CategoryRepository.create(
            db,
            name=payload.name,
            description=payload.description,
            is_active=payload.is_active,
            created_by=admin_user.id,
        )
        return CategorySingleResponse(
            status_code=status.HTTP_201_CREATED,
            message="Category created successfully.",
            category=cls._to_item(category, 0),
        )

    @classmethod
    def update_category(
        cls,
        db: Session,
        category_id: int,
        payload: CategoryUpdate,
    ) -> CategorySingleResponse:
        """Update category details (admin only)."""
        category = CategoryRepository.get_by_id(db, category_id)
        if category is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found.",
            )

        if payload.name is not None:
            conflict = CategoryRepository.get_by_name(db, payload.name)
            if conflict is not None and conflict.id != category.id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="A category with this name already exists.",
                )

        updated = CategoryRepository.update(
            db,
            category,
            name=payload.name,
            description=payload.description,
            is_active=payload.is_active,
        )
        count = CategoryRepository.get_product_count(db, updated.id)
        return CategorySingleResponse(
            message="Category updated successfully.",
            category=cls._to_item(updated, count),
        )

    @classmethod
    def delete_category(cls, db: Session, category_id: int) -> MessageResponse:
        """Delete a category (admin only)."""
        category = CategoryRepository.get_by_id(db, category_id)
        if category is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found.",
            )
        CategoryRepository.delete(db, category)
        return MessageResponse(message="Category deleted successfully.")

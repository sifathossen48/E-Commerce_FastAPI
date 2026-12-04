from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import require_admin
from app.models.user import User
from app.schemas.auth import MessageResponse
from app.schemas.category import (
    CategoryCreate,
    CategoryDetailListResponse,
    CategorySingleResponse,
    CategoryUpdate,
)
from app.services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get(
    "",
    response_model=CategoryDetailListResponse,
    summary="List product categories with product counts",
)
def list_categories(
    db: Annotated[Session, Depends(get_db)],
    search: Annotated[str | None, Query(max_length=100)] = None,
    include_inactive: bool = False,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> CategoryDetailListResponse:
    """List categories with optional search and linked product counts."""
    return CategoryService.list_categories(
        db,
        search=search,
        include_inactive=include_inactive,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/{category_id}",
    response_model=CategorySingleResponse,
    summary="Get category details by ID",
)
def get_category(
    category_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> CategorySingleResponse:
    """Return a single category and its linked product count."""
    return CategoryService.get_category(db, category_id)


@router.post(
    "",
    response_model=CategorySingleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Admin: Create a new category",
)
def create_category(
    payload: CategoryCreate,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> CategorySingleResponse:
    """Create a new product category (admin only)."""
    return CategoryService.create_category(db, payload, current_admin)


@router.patch(
    "/{category_id}",
    response_model=CategorySingleResponse,
    summary="Admin: Update a category",
)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    _current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> CategorySingleResponse:
    """Update a category and sync its name on linked products (admin only)."""
    return CategoryService.update_category(db, category_id, payload)


@router.delete(
    "/{category_id}",
    response_model=MessageResponse,
    summary="Admin: Delete a category",
)
def delete_category(
    category_id: int,
    _current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> MessageResponse:
    """Delete a category (admin only)."""
    return CategoryService.delete_category(db, category_id)

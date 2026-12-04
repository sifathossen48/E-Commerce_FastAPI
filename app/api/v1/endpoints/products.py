from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import require_admin
from app.models.user import User
from app.schemas.auth import MessageResponse
from app.schemas.product import (
    CategoryListResponse,
    ImageUploadResponse,
    ProductCreate,
    ProductListResponse,
    ProductSingleResponse,
    ProductUpdate,
)
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])


@router.get(
    "",
    response_model=ProductListResponse,
    summary="List products with category and price range filters",
)
def list_products(
    db: Annotated[Session, Depends(get_db)],
    search: Annotated[str | None, Query(max_length=100)] = None,
    category_id: Annotated[int | None, Query(gt=0)] = None,
    category: Annotated[str | None, Query(max_length=100)] = None,
    min_price: Annotated[float | None, Query(ge=0)] = None,
    max_price: Annotated[float | None, Query(ge=0)] = None,
    include_inactive: bool = False,
    sort_by: Literal["newest", "price_asc", "price_desc", "name_asc"] = "newest",
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> ProductListResponse:
    """Show product list with optional search, category, and min/max price range filter."""
    return ProductService.list_products(
        db,
        search=search,
        category_id=category_id,
        category=category,
        min_price=min_price,
        max_price=max_price,
        include_inactive=include_inactive,
        sort_by=sort_by,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/categories",
    response_model=CategoryListResponse,
    summary="List available product categories",
)
def list_categories(
    db: Annotated[Session, Depends(get_db)],
) -> CategoryListResponse:
    """Return all distinct active product categories."""
    return ProductService.list_categories(db)


@router.get(
    "/{product_id}",
    response_model=ProductSingleResponse,
    summary="Get product details by ID",
)
def get_product(
    product_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> ProductSingleResponse:
    """Return details for a single product."""
    return ProductService.get_product(db, product_id)


@router.post(
    "",
    response_model=ProductSingleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Admin: Create a new product",
)
def create_product(
    payload: ProductCreate,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> ProductSingleResponse:
    """Create a product with name, category, price, and image (admin only)."""
    return ProductService.create_product(db, payload, current_admin)


@router.post(
    "/upload-image",
    response_model=ImageUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Admin: Upload a product image file",
)
async def upload_product_image(
    _current_admin: Annotated[User, Depends(require_admin)],
    file: UploadFile = File(...),
) -> ImageUploadResponse:
    """Upload a product image and return its URL path (admin only)."""
    return await ProductService.upload_image(file)


@router.patch(
    "/{product_id}",
    response_model=ProductSingleResponse,
    summary="Admin: Update an existing product",
)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> ProductSingleResponse:
    """Update product fields (admin only)."""
    return ProductService.update_product(db, product_id, payload, current_admin)


@router.delete(
    "/{product_id}",
    response_model=MessageResponse,
    summary="Admin: Delete a product",
)
def delete_product(
    product_id: int,
    _current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> MessageResponse:
    """Delete a product from the catalog (admin only)."""
    return ProductService.delete_product(db, product_id)

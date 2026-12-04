from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CategoryCreate(BaseModel):
    """Payload for an admin to create a new product category."""

    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    is_active: bool = True


class CategoryUpdate(BaseModel):
    """Payload for an admin to update an existing category."""

    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    is_active: bool | None = None


class CategoryBrief(BaseModel):
    """Compact category representation embedded inside product responses."""

    id: int
    name: str
    slug: str

    model_config = ConfigDict(from_attributes=True)


class CategoryItem(BaseModel):
    """Serialized category item."""

    id: int
    name: str
    slug: str
    description: str | None
    is_active: bool
    created_by: int | None
    product_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CategorySingleResponse(BaseModel):
    """Response containing a single category."""

    success: bool = True
    status_code: int = 200
    message: str
    category: CategoryItem


class CategoryDetailListResponse(BaseModel):
    """Response containing a list of category objects."""

    success: bool = True
    status_code: int = 200
    message: str = "Categories retrieved successfully."
    total: int
    categories: list[CategoryItem]

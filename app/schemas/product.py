from datetime import datetime

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, model_validator

from app.schemas.category import CategoryBrief


class ProductCreate(BaseModel):
    """Payload for an admin to create a new product linked to a category."""

    name: str = Field(min_length=2, max_length=150)
    category_id: int | None = Field(default=None, gt=0)
    category: str | None = Field(default=None, min_length=2, max_length=100)
    price: float = Field(gt=0, validation_alias=AliasChoices("price", "prize"))
    image: str | None = Field(default=None, max_length=500)
    description: str | None = Field(default=None, max_length=2000)
    stock: int = Field(default=100, ge=0)
    is_active: bool = True

    @model_validator(mode="after")
    def validate_category_reference(self) -> "ProductCreate":
        if self.category_id is None and (self.category is None or not self.category.strip()):
            raise ValueError("Either category_id or category name must be provided.")
        return self


class ProductUpdate(BaseModel):
    """Payload for an admin to update an existing product."""

    name: str | None = Field(default=None, min_length=2, max_length=150)
    category_id: int | None = Field(default=None, gt=0)
    category: str | None = Field(default=None, min_length=2, max_length=100)
    price: float | None = Field(
        default=None,
        gt=0,
        validation_alias=AliasChoices("price", "prize"),
    )
    image: str | None = Field(default=None, max_length=500)
    description: str | None = Field(default=None, max_length=2000)
    stock: int | None = Field(default=None, ge=0)
    is_active: bool | None = None


class ProductItem(BaseModel):
    """Serialized product item with category relationship."""

    id: int
    name: str
    category_id: int | None
    category: str
    category_detail: CategoryBrief | None = Field(
        default=None,
        validation_alias="category_rel",
    )
    price: float
    image: str | None
    description: str | None
    stock: int
    is_active: bool
    created_by: int | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class ProductSingleResponse(BaseModel):
    """Response containing a single product."""

    success: bool = True
    status_code: int = 200
    message: str
    product: ProductItem


class ProductListResponse(BaseModel):
    """Response containing a filtered list of products."""

    success: bool = True
    status_code: int = 200
    message: str = "Products retrieved successfully."
    total: int
    products: list[ProductItem]


class CategoryListResponse(BaseModel):
    """Response containing available product category names."""

    success: bool = True
    status_code: int = 200
    message: str = "Categories retrieved successfully."
    categories: list[str]


class ImageUploadResponse(BaseModel):
    """Response returned after uploading a product image."""

    success: bool = True
    status_code: int = 201
    message: str = "Product image uploaded successfully."
    image_url: str

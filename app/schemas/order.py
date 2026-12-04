from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.order import OrderStatus


class OrderItemInput(BaseModel):
    """Single line item when placing a multi-item order."""

    product_id: int = Field(gt=0)
    quantity: int = Field(default=1, ge=1, le=100)


class BuyProductRequest(BaseModel):
    """Quick payload for buying a single product."""

    product_id: int = Field(gt=0)
    quantity: int = Field(default=1, ge=1, le=100)
    shipping_address: str | None = Field(default=None, max_length=300)


class OrderCreateRequest(BaseModel):
    """Payload for placing an order with one or more products."""

    items: list[OrderItemInput] = Field(min_length=1)
    shipping_address: str | None = Field(default=None, max_length=300)


class OrderStatusUpdateRequest(BaseModel):
    """Payload for an admin to update order status."""

    status: OrderStatus


class OrderItemResponse(BaseModel):
    """Serialized line item in an order."""

    id: int
    product_id: int | None
    product_name: str
    product_image: str | None
    quantity: int
    unit_price: float
    subtotal: float

    model_config = ConfigDict(from_attributes=True)


class OrderData(BaseModel):
    """Serialized order with line items."""

    id: int
    user_id: int
    total_amount: float
    status: OrderStatus
    shipping_address: str | None
    created_at: datetime
    updated_at: datetime
    items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)


class OrderSingleResponse(BaseModel):
    """Response containing a single order."""

    success: bool = True
    status_code: int = 200
    message: str
    order: OrderData


class OrderListResponse(BaseModel):
    """Response containing a list of orders."""

    success: bool = True
    status_code: int = 200
    message: str = "Orders retrieved successfully."
    total: int
    orders: list[OrderData]

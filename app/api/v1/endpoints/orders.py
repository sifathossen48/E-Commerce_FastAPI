from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import get_current_active_user, require_admin
from app.models.user import User
from app.schemas.order import (
    BuyProductRequest,
    OrderCreateRequest,
    OrderListResponse,
    OrderSingleResponse,
    OrderStatusUpdateRequest,
)
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post(
    "/buy",
    response_model=OrderSingleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Buy a single product",
)
def buy_product(
    payload: BuyProductRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[Session, Depends(get_db)],
) -> OrderSingleResponse:
    """Purchase a single product by ID and quantity (authenticated user)."""
    return OrderService.buy_product(db, current_user, payload)


@router.post(
    "",
    response_model=OrderSingleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Place an order with one or more products",
)
def create_order(
    payload: OrderCreateRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[Session, Depends(get_db)],
) -> OrderSingleResponse:
    """Place a multi-item purchase order (authenticated user)."""
    return OrderService.create_order(db, current_user, payload)


@router.get(
    "",
    response_model=OrderListResponse,
    summary="List current user's orders",
)
def list_my_orders(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[Session, Depends(get_db)],
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> OrderListResponse:
    """Return purchase orders for the authenticated user."""
    return OrderService.list_my_orders(db, current_user, skip=skip, limit=limit)


@router.get(
    "/admin/all",
    response_model=OrderListResponse,
    summary="Admin: List all orders",
)
def list_all_orders(
    _current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> OrderListResponse:
    """Return all customer orders across the store (admin only)."""
    return OrderService.list_all_orders(db, skip=skip, limit=limit)


@router.patch(
    "/admin/{order_id}/status",
    response_model=OrderSingleResponse,
    summary="Admin: Update order status",
)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdateRequest,
    _current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> OrderSingleResponse:
    """Update order status and restore stock if cancelled (admin only)."""
    return OrderService.update_order_status(db, order_id, payload)


@router.get(
    "/{order_id}",
    response_model=OrderSingleResponse,
    summary="Get order details by ID",
)
def get_order(
    order_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[Session, Depends(get_db)],
) -> OrderSingleResponse:
    """Return order details if owned by current user or requested by admin."""
    return OrderService.get_order(db, order_id, current_user)

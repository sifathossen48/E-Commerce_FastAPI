from collections import defaultdict

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.order import OrderStatus
from app.models.user import User, UserRole
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order import (
    BuyProductRequest,
    OrderCreateRequest,
    OrderData,
    OrderItemInput,
    OrderListResponse,
    OrderSingleResponse,
    OrderStatusUpdateRequest,
)


class OrderService:
    """Business logic for customer product purchases and admin order management."""

    @classmethod
    def buy_product(
        cls,
        db: Session,
        user: User,
        payload: BuyProductRequest,
    ) -> OrderSingleResponse:
        """Purchase a single product directly."""
        order_payload = OrderCreateRequest(
            items=[
                OrderItemInput(
                    product_id=payload.product_id,
                    quantity=payload.quantity,
                )
            ],
            shipping_address=payload.shipping_address,
        )
        return cls.create_order(db, user, order_payload)

    @classmethod
    def create_order(
        cls,
        db: Session,
        user: User,
        payload: OrderCreateRequest,
    ) -> OrderSingleResponse:
        """Validate stock, deduct inventory, and create a purchase order."""
        merged_quantities: dict[int, int] = defaultdict(int)
        for item in payload.items:
            merged_quantities[item.product_id] += item.quantity

        items_data: list[dict] = []
        total_amount = 0.0
        products_to_update = []

        for product_id, quantity in merged_quantities.items():
            product = ProductRepository.get_by_id(db, product_id)
            if product is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Product #{product_id} not found.",
                )
            if not product.is_active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Product '{product.name}' is currently unavailable.",
                )
            if product.stock < quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f"Insufficient stock for '{product.name}'. "
                        f"Available: {product.stock}."
                    ),
                )

            unit_price = float(product.price)
            subtotal = round(unit_price * quantity, 2)
            total_amount = round(total_amount + subtotal, 2)
            products_to_update.append((product, quantity))
            items_data.append(
                {
                    "product_id": product.id,
                    "product_name": product.name,
                    "product_image": product.image,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "subtotal": subtotal,
                }
            )

        for product, quantity in products_to_update:
            product.stock -= quantity
            db.add(product)

        order = OrderRepository.create_order(
            db,
            user_id=user.id,
            total_amount=total_amount,
            shipping_address=payload.shipping_address,
            items_data=items_data,
        )
        return OrderSingleResponse(
            status_code=status.HTTP_201_CREATED,
            message="Order placed successfully.",
            order=OrderData.model_validate(order),
        )

    @classmethod
    def list_my_orders(
        cls,
        db: Session,
        user: User,
        *,
        skip: int = 0,
        limit: int = 50,
    ) -> OrderListResponse:
        """Return orders placed by the authenticated user."""
        orders, total = OrderRepository.list_by_user(
            db,
            user.id,
            skip=skip,
            limit=limit,
        )
        return OrderListResponse(
            total=total,
            orders=[OrderData.model_validate(o) for o in orders],
        )

    @classmethod
    def get_order(
        cls,
        db: Session,
        order_id: int,
        current_user: User,
    ) -> OrderSingleResponse:
        """Return a single order if owned by current_user or requested by an admin."""
        order = OrderRepository.get_by_id(db, order_id)
        if order is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found.",
            )
        if (
            order.user_id != current_user.id
            and current_user.role != UserRole.ADMIN.value
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to view this order.",
            )
        return OrderSingleResponse(
            message="Order retrieved successfully.",
            order=OrderData.model_validate(order),
        )

    @classmethod
    def list_all_orders(
        cls,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 50,
    ) -> OrderListResponse:
        """Return all customer orders (admin only)."""
        orders, total = OrderRepository.list_all(db, skip=skip, limit=limit)
        return OrderListResponse(
            total=total,
            orders=[OrderData.model_validate(o) for o in orders],
        )

    @classmethod
    def update_order_status(
        cls,
        db: Session,
        order_id: int,
        payload: OrderStatusUpdateRequest,
    ) -> OrderSingleResponse:
        """Update an order's status and restore product stock if cancelled."""
        order = OrderRepository.get_by_id(db, order_id)
        if order is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found.",
            )

        if (
            payload.status == OrderStatus.CANCELLED
            and order.status != OrderStatus.CANCELLED.value
        ):
            for item in order.items:
                if item.product_id is not None:
                    product = ProductRepository.get_by_id(db, item.product_id)
                    if product is not None:
                        product.stock += item.quantity
                        db.add(product)

        updated = OrderRepository.update_status(db, order, payload.status.value)
        return OrderSingleResponse(
            message="Order status updated successfully.",
            order=OrderData.model_validate(updated),
        )

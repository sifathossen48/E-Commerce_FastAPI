from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.order import Order, OrderItem


class OrderRepository:
    """Data-access layer for Order and OrderItem persistence."""

    @classmethod
    def get_by_id(cls, db: Session, order_id: int) -> Order | None:
        """Fetch an order with its line items preloaded."""
        stmt = (
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.id == order_id)
        )
        return db.scalar(stmt)

    @classmethod
    def list_by_user(
        cls,
        db: Session,
        user_id: int,
        *,
        skip: int = 0,
        limit: int = 50,
    ) -> tuple[list[Order], int]:
        """Return orders belonging to a specific user."""
        total = (
            db.scalar(select(func.count(Order.id)).where(Order.user_id == user_id))
            or 0
        )
        stmt = (
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.user_id == user_id)
            .order_by(Order.id.desc())
            .offset(skip)
            .limit(limit)
        )
        orders = list(db.scalars(stmt).all())
        return orders, total

    @classmethod
    def list_all(
        cls,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 50,
    ) -> tuple[list[Order], int]:
        """Return all orders across all users (for admin panel)."""
        total = db.scalar(select(func.count(Order.id))) or 0
        stmt = (
            select(Order)
            .options(selectinload(Order.items))
            .order_by(Order.id.desc())
            .offset(skip)
            .limit(limit)
        )
        orders = list(db.scalars(stmt).all())
        return orders, total

    @classmethod
    def create_order(
        cls,
        db: Session,
        *,
        user_id: int,
        total_amount: float,
        shipping_address: str | None,
        items_data: list[dict],
    ) -> Order:
        """Create an order and its line items in the current transaction."""
        order = Order(
            user_id=user_id,
            total_amount=round(total_amount, 2),
            shipping_address=shipping_address.strip() if shipping_address else None,
        )
        for item in items_data:
            order.items.append(
                OrderItem(
                    product_id=item["product_id"],
                    product_name=item["product_name"],
                    product_image=item["product_image"],
                    quantity=item["quantity"],
                    unit_price=item["unit_price"],
                    subtotal=item["subtotal"],
                )
            )
        db.add(order)
        db.commit()
        db.refresh(order)
        return cls.get_by_id(db, order.id) or order

    @classmethod
    def update_status(cls, db: Session, order: Order, new_status: str) -> Order:
        """Update an order's status."""
        order.status = new_status
        db.add(order)
        db.commit()
        return cls.get_by_id(db, order.id) or order

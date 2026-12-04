from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.order import Order
from app.models.otp import OTPCode
from app.models.product import Product
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository


class AdminRepository:
    """Data-access layer for admin dashboard queries and user management."""

    @classmethod
    def get_stats(cls, db: Session) -> dict[str, int]:
        """Compute summary counts for users, OTPs, products, and orders."""
        total_users = db.scalar(select(func.count(User.id))) or 0
        active_users = (
            db.scalar(select(func.count(User.id)).where(User.is_active.is_(True))) or 0
        )
        verified_users = (
            db.scalar(select(func.count(User.id)).where(User.is_verified.is_(True)))
            or 0
        )
        admin_users = (
            db.scalar(
                select(func.count(User.id)).where(User.role == UserRole.ADMIN.value)
            )
            or 0
        )
        total_otps = db.scalar(select(func.count(OTPCode.id))) or 0
        total_categories = db.scalar(select(func.count(Category.id))) or 0
        total_products = db.scalar(select(func.count(Product.id))) or 0
        total_orders = db.scalar(select(func.count(Order.id))) or 0
        return {
            "total_users": total_users,
            "active_users": active_users,
            "verified_users": verified_users,
            "admin_users": admin_users,
            "total_otps": total_otps,
            "total_categories": total_categories,
            "total_products": total_products,
            "total_orders": total_orders,
        }

    @classmethod
    def list_users(
        cls,
        db: Session,
        *,
        search: str | None = None,
        role: str | None = None,
        is_active: bool | None = None,
        skip: int = 0,
        limit: int = 50,
    ) -> tuple[list[User], int]:
        """Return filtered users and the total matching count."""
        filters = []
        if search:
            pattern = f"%{search.strip().lower()}%"
            filters.append(
                or_(
                    func.lower(User.email).like(pattern),
                    func.lower(User.full_name).like(pattern),
                )
            )
        if role is not None:
            filters.append(User.role == role)
        if is_active is not None:
            filters.append(User.is_active.is_(is_active))

        count_stmt = select(func.count(User.id)).where(*filters)
        total = db.scalar(count_stmt) or 0

        stmt = (
            select(User)
            .where(*filters)
            .order_by(User.id.desc())
            .offset(skip)
            .limit(limit)
        )
        users = list(db.scalars(stmt).all())
        return users, total

    @classmethod
    def create_user(
        cls,
        db: Session,
        *,
        email: str,
        full_name: str,
        hashed_password: str,
        role: str,
        is_active: bool,
        is_verified: bool,
    ) -> User:
        """Create a user with explicit admin-specified flags."""
        user = User(
            email=UserRepository.normalize_email(email),
            full_name=full_name.strip(),
            hashed_password=hashed_password,
            role=role,
            is_active=is_active,
            is_verified=is_verified,
            two_factor_enabled=False,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @classmethod
    def update_user(
        cls,
        db: Session,
        user: User,
        *,
        full_name: str | None = None,
        role: str | None = None,
        is_active: bool | None = None,
        is_verified: bool | None = None,
        two_factor_enabled: bool | None = None,
    ) -> User:
        """Apply partial updates to a user record."""
        if full_name is not None:
            user.full_name = full_name.strip()
        if role is not None:
            user.role = role
        if is_active is not None:
            user.is_active = is_active
        if is_verified is not None:
            user.is_verified = is_verified
        if two_factor_enabled is not None:
            user.two_factor_enabled = two_factor_enabled
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @classmethod
    def delete_user(cls, db: Session, user: User) -> None:
        """Delete a user record."""
        db.delete(user)
        db.commit()

    @classmethod
    def list_otps(
        cls,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 50,
    ) -> tuple[list[tuple[OTPCode, str]], int]:
        """Return recent OTP records joined with the user's email."""
        total = db.scalar(select(func.count(OTPCode.id))) or 0
        stmt = (
            select(OTPCode, User.email)
            .join(User, User.id == OTPCode.user_id)
            .order_by(OTPCode.id.desc())
            .offset(skip)
            .limit(limit)
        )
        rows = [(otp, email) for otp, email in db.execute(stmt).all()]
        return rows, total

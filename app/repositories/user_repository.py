from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User, UserRole


class UserRepository:
    """Data-access layer for User persistence operations."""

    @staticmethod
    def normalize_email(email: str) -> str:
        """Normalize an email address for consistent lookups."""
        return email.strip().lower()

    @classmethod
    def get_by_id(cls, db: Session, user_id: int) -> User | None:
        """Fetch a user by primary key."""
        return db.get(User, user_id)

    @classmethod
    def get_by_email(cls, db: Session, email: str) -> User | None:
        """Fetch a user by normalized email address."""
        normalized = cls.normalize_email(email)
        stmt = select(User).where(User.email == normalized)
        return db.scalar(stmt)

    @classmethod
    def create(
        cls,
        db: Session,
        *,
        email: str,
        full_name: str,
        hashed_password: str,
        role: str = UserRole.CUSTOMER.value,
    ) -> User:
        """Persist a new user record and return the refreshed entity."""
        user = User(
            email=cls.normalize_email(email),
            full_name=full_name.strip(),
            hashed_password=hashed_password,
            role=role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @classmethod
    def update_profile(
        cls,
        db: Session,
        user: User,
        *,
        full_name: str | None = None,
    ) -> User:
        """Update mutable user profile fields."""
        if full_name is not None:
            user.full_name = full_name.strip()
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @classmethod
    def update_password(cls, db: Session, user: User, hashed_password: str) -> User:
        """Persist an updated password hash for an existing user."""
        user.hashed_password = hashed_password
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @classmethod
    def mark_verified(cls, db: Session, user: User) -> User:
        """Mark a user's account as verified."""
        user.is_verified = True
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @classmethod
    def set_two_factor(cls, db: Session, user: User, enabled: bool) -> User:
        """Enable or disable two-factor authentication for a user."""
        user.two_factor_enabled = enabled
        db.add(user)
        db.commit()
        db.refresh(user)
        return user


from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.user import User, UserRole
from app.repositories.admin_repository import AdminRepository
from app.repositories.user_repository import UserRepository
from app.schemas.admin import (
    AdminOTPListResponse,
    AdminOTPRecordItem,
    AdminStatsResponse,
    AdminUserCreate,
    AdminUserItem,
    AdminUserListResponse,
    AdminUserSingleResponse,
    AdminUserUpdate,
)
from app.schemas.auth import MessageResponse


class AdminService:
    """Business logic for admin panel dashboard stats, user management, and OTP monitoring."""

    @classmethod
    def get_dashboard_stats(cls, db: Session) -> AdminStatsResponse:
        """Return aggregate user and OTP statistics."""
        stats = AdminRepository.get_stats(db)
        return AdminStatsResponse(**stats)

    @classmethod
    def list_users(
        cls,
        db: Session,
        *,
        search: str | None = None,
        role: UserRole | None = None,
        is_active: bool | None = None,
        skip: int = 0,
        limit: int = 50,
    ) -> AdminUserListResponse:
        """Return a filtered list of users."""
        users, total = AdminRepository.list_users(
            db,
            search=search,
            role=role.value if role is not None else None,
            is_active=is_active,
            skip=skip,
            limit=limit,
        )
        return AdminUserListResponse(
            total=total,
            users=[AdminUserItem.model_validate(u) for u in users],
        )

    @classmethod
    def get_user(cls, db: Session, user_id: int) -> AdminUserSingleResponse:
        """Fetch a single user by ID or raise 404."""
        user = UserRepository.get_by_id(db, user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        return AdminUserSingleResponse(
            message="User retrieved successfully.",
            user=AdminUserItem.model_validate(user),
        )

    @classmethod
    def create_user(
        cls,
        db: Session,
        payload: AdminUserCreate,
    ) -> AdminUserSingleResponse:
        """Create a new user from the admin panel."""
        existing = UserRepository.get_by_email(db, payload.email)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists.",
            )

        user = AdminRepository.create_user(
            db,
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=get_password_hash(payload.password),
            role=payload.role.value,
            is_active=payload.is_active,
            is_verified=payload.is_verified,
        )
        return AdminUserSingleResponse(
            status_code=status.HTTP_201_CREATED,
            message="User created successfully.",
            user=AdminUserItem.model_validate(user),
        )

    @classmethod
    def update_user(
        cls,
        db: Session,
        user_id: int,
        payload: AdminUserUpdate,
        current_admin: User,
    ) -> AdminUserSingleResponse:
        """Update a user's profile, role, or security flags."""
        user = UserRepository.get_by_id(db, user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )

        if user.id == current_admin.id:
            if payload.is_active is False:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="You cannot deactivate your own admin account.",
                )
            if payload.role is not None and payload.role != UserRole.ADMIN:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="You cannot remove admin role from your own account.",
                )

        updated = AdminRepository.update_user(
            db,
            user,
            full_name=payload.full_name,
            role=payload.role.value if payload.role is not None else None,
            is_active=payload.is_active,
            is_verified=payload.is_verified,
            two_factor_enabled=payload.two_factor_enabled,
        )
        return AdminUserSingleResponse(
            message="User updated successfully.",
            user=AdminUserItem.model_validate(updated),
        )

    @classmethod
    def delete_user(
        cls,
        db: Session,
        user_id: int,
        current_admin: User,
    ) -> MessageResponse:
        """Delete a user account (preventing self-deletion)."""
        user = UserRepository.get_by_id(db, user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        if user.id == current_admin.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot delete your own admin account.",
            )
        AdminRepository.delete_user(db, user)
        return MessageResponse(message="User deleted successfully.")

    @classmethod
    def list_otps(
        cls,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 50,
    ) -> AdminOTPListResponse:
        """Return recent masked OTP records for security auditing."""
        rows, total = AdminRepository.list_otps(db, skip=skip, limit=limit)
        items = [
            AdminOTPRecordItem(
                id=otp.id,
                user_id=otp.user_id,
                user_email=email,
                purpose=otp.purpose,
                attempts=otp.attempts,
                is_used=otp.is_used,
                expires_at=otp.expires_at,
                created_at=otp.created_at,
            )
            for otp, email in rows
        ]
        return AdminOTPListResponse(total=total, otps=items)

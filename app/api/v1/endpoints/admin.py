from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import require_admin
from app.models.user import User, UserRole
from app.schemas.admin import (
    AdminOTPListResponse,
    AdminStatsResponse,
    AdminUserCreate,
    AdminUserListResponse,
    AdminUserSingleResponse,
    AdminUserUpdate,
)
from app.schemas.auth import MessageResponse
from app.services.admin_service import AdminService

router = APIRouter(
    prefix="/admin",
    tags=["Admin Panel"],
    dependencies=[Depends(require_admin)],
)


@router.get(
    "/stats",
    response_model=AdminStatsResponse,
    summary="Get admin dashboard summary statistics",
)
def get_stats(
    db: Annotated[Session, Depends(get_db)],
) -> AdminStatsResponse:
    """Return user and OTP counts for the admin dashboard."""
    return AdminService.get_dashboard_stats(db)


@router.get(
    "/users",
    response_model=AdminUserListResponse,
    summary="List and filter users",
)
def list_users(
    db: Annotated[Session, Depends(get_db)],
    search: Annotated[str | None, Query(max_length=100)] = None,
    role: UserRole | None = None,
    is_active: bool | None = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> AdminUserListResponse:
    """List users with optional search, role, active filter, and pagination."""
    return AdminService.list_users(
        db,
        search=search,
        role=role,
        is_active=is_active,
        skip=skip,
        limit=limit,
    )


@router.post(
    "/users",
    response_model=AdminUserSingleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user from the admin panel",
)
def create_user(
    payload: AdminUserCreate,
    db: Annotated[Session, Depends(get_db)],
) -> AdminUserSingleResponse:
    """Create a user with explicit role and verification flags."""
    return AdminService.create_user(db, payload)


@router.get(
    "/users/{user_id}",
    response_model=AdminUserSingleResponse,
    summary="Get a single user by ID",
)
def get_user(
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> AdminUserSingleResponse:
    """Fetch a single user record by ID."""
    return AdminService.get_user(db, user_id)


@router.patch(
    "/users/{user_id}",
    response_model=AdminUserSingleResponse,
    summary="Update a user's role or status",
)
def update_user(
    user_id: int,
    payload: AdminUserUpdate,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> AdminUserSingleResponse:
    """Update a user's full_name, role, is_active, is_verified, or two_factor_enabled."""
    return AdminService.update_user(db, user_id, payload, current_admin)


@router.delete(
    "/users/{user_id}",
    response_model=MessageResponse,
    summary="Delete a user account",
)
def delete_user(
    user_id: int,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> MessageResponse:
    """Delete a user account (cannot delete your own active admin account)."""
    return AdminService.delete_user(db, user_id, current_admin)


@router.get(
    "/otps",
    response_model=AdminOTPListResponse,
    summary="List recent OTP verification logs",
)
def list_otps(
    db: Annotated[Session, Depends(get_db)],
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> AdminOTPListResponse:
    """Return recent masked OTP audit logs."""
    return AdminService.list_otps(db, skip=skip, limit=limit)

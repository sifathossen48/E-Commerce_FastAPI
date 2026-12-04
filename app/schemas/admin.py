from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.user import UserRole


class AdminUserItem(BaseModel):
    """Serialized user item returned inside admin endpoints."""

    id: int
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool
    is_verified: bool
    two_factor_enabled: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminUserCreate(BaseModel):
    """Payload for an admin to create a new user account."""

    email: EmailStr
    full_name: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=8, max_length=128)
    role: UserRole = UserRole.CUSTOMER
    is_active: bool = True
    is_verified: bool = True


class AdminUserUpdate(BaseModel):
    """Payload for an admin to update user role or account flags."""

    full_name: str | None = Field(default=None, min_length=2, max_length=100)
    role: UserRole | None = None
    is_active: bool | None = None
    is_verified: bool | None = None
    two_factor_enabled: bool | None = None


class AdminStatsResponse(BaseModel):
    """Dashboard summary counts for the admin panel."""

    success: bool = True
    status_code: int = 200
    message: str = "Admin dashboard stats retrieved successfully."
    total_users: int
    active_users: int
    verified_users: int
    admin_users: int
    total_otps: int
    total_categories: int
    total_products: int
    total_orders: int


class AdminUserListResponse(BaseModel):
    """Paginated/filtered list of users for the admin panel."""

    success: bool = True
    status_code: int = 200
    message: str = "Users retrieved successfully."
    total: int
    users: list[AdminUserItem]


class AdminUserSingleResponse(BaseModel):
    """Single user response for admin create/read/update actions."""

    success: bool = True
    status_code: int = 200
    message: str
    user: AdminUserItem


class AdminOTPRecordItem(BaseModel):
    """Masked OTP audit log item (never exposes raw OTP or hash)."""

    id: int
    user_id: int
    user_email: EmailStr
    purpose: str
    attempts: int
    is_used: bool
    expires_at: datetime
    created_at: datetime


class AdminOTPListResponse(BaseModel):
    """List of recent OTP records for admin security monitoring."""

    success: bool = True
    status_code: int = 200
    message: str = "OTP logs retrieved successfully."
    total: int
    otps: list[AdminOTPRecordItem]

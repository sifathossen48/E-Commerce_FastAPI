from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """JSON payload for email/password login."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    """JWT access and refresh token response."""

    success: bool = True
    status_code: int = 200
    message: str = "Authentication successful."
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LoginResponse(BaseModel):
    """Login response supporting both direct JWT tokens and 2FA challenge."""

    success: bool = True
    status_code: int = 200
    message: str | None = None
    access_token: str | None = None
    refresh_token: str | None = None
    token_type: str = "bearer"
    requires_2fa: bool = False
    two_factor_token: str | None = None
    debug_otp: str | None = None


class RefreshTokenRequest(BaseModel):
    """Payload to exchange a refresh token for a new token pair."""

    refresh_token: str = Field(min_length=1)


class ChangePasswordRequest(BaseModel):
    """Payload to change an authenticated user's password."""

    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class MessageResponse(BaseModel):
    """Generic message response."""

    success: bool = True
    status_code: int = 200
    message: str


from pydantic import BaseModel, EmailStr, Field

from app.models.otp import OTPPurpose


class SendOTPRequest(BaseModel):
    """Payload to request/resend an OTP for one of the 3 verification types."""

    email: EmailStr
    purpose: OTPPurpose


class SendOTPResponse(BaseModel):
    """Response after sending a verification OTP."""

    success: bool = True
    status_code: int = 200
    message: str
    purpose: OTPPurpose
    debug_otp: str | None = None


class ForgotPasswordRequest(BaseModel):
    """Payload to request a password-reset OTP."""

    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    """Response after requesting a password-reset OTP."""

    success: bool = True
    status_code: int = 200
    message: str
    debug_otp: str | None = None


class VerifyOTPRequest(BaseModel):
    """Payload to verify an OTP for account, two-factor, or password-reset verification."""

    email: EmailStr
    otp: str = Field(min_length=4, max_length=12, pattern=r"^\d+$")
    purpose: OTPPurpose = OTPPurpose.PASSWORD_RESET
    two_factor_token: str | None = None


class VerifyOTPResponse(BaseModel):
    """Response returned when OTP verification succeeds."""

    success: bool = True
    status_code: int = 200
    message: str
    purpose: OTPPurpose
    verified: bool = True
    reset_token: str | None = None
    access_token: str | None = None
    refresh_token: str | None = None
    token_type: str = "bearer"


class ResetPasswordRequest(BaseModel):
    """Payload to complete password reset using a verified reset token."""

    reset_token: str = Field(min_length=1)
    new_password: str = Field(min_length=8, max_length=128)


class TwoFactorDisableRequest(BaseModel):
    """Payload to disable two-factor authentication."""

    password: str = Field(min_length=1, max_length=128)


class TwoFactorStatusResponse(BaseModel):
    """Response reflecting the user's two-factor authentication state."""

    success: bool = True
    status_code: int = 200
    message: str
    two_factor_enabled: bool

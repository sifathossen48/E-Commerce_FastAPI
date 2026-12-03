from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import get_current_active_user
from app.models.user import User
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    LoginResponse,
    MessageResponse,
    RefreshTokenRequest,
    TokenResponse,
)
from app.schemas.otp import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    ResetPasswordRequest,
    SendOTPRequest,
    SendOTPResponse,
    TwoFactorDisableRequest,
    TwoFactorStatusResponse,
    VerifyOTPRequest,
    VerifyOTPResponse,
)
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.auth_service import AuthService
from app.services.password_reset_service import PasswordResetService
from app.services.verification_service import VerificationService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
)
def register(
    payload: UserCreate,
    db: Annotated[Session, Depends(get_db)],
) -> UserResponse:
    """Create a new customer user account."""
    user = AuthService.register(db, payload)
    return UserResponse.model_validate(user).model_copy(
        update={
            "status_code": status.HTTP_201_CREATED,
            "message": "User registered successfully.",
        }
    )


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Authenticate with email and password (JSON)",
)
def login(
    payload: LoginRequest,
    db: Annotated[Session, Depends(get_db)],
) -> LoginResponse:
    """Authenticate using JSON email and password; returns tokens or 2FA challenge."""
    return AuthService.login(db, payload.email, payload.password)


@router.post(
    "/token",
    response_model=TokenResponse,
    summary="OAuth2 password flow token endpoint (Swagger UI)",
)
def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[Session, Depends(get_db)],
) -> TokenResponse:
    """Authenticate using OAuth2 form data (username=email, password)."""
    return AuthService.login_oauth_form(db, form_data.username, form_data.password)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access and refresh tokens",
)
def refresh_token(
    payload: RefreshTokenRequest,
    db: Annotated[Session, Depends(get_db)],
) -> TokenResponse:
    """Exchange a valid refresh token for a new access and refresh token pair."""
    return AuthService.refresh_tokens(db, payload.refresh_token)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current authenticated user",
)
def read_current_user(
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> UserResponse:
    """Return the authenticated user's profile."""
    return UserResponse.model_validate(current_user).model_copy(
        update={
            "status_code": status.HTTP_200_OK,
            "message": "User profile retrieved successfully.",
        }
    )


@router.patch(
    "/me",
    response_model=UserResponse,
    summary="Update current authenticated user profile",
)
def update_current_user(
    payload: UserUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[Session, Depends(get_db)],
) -> UserResponse:
    """Update the authenticated user's profile fields."""
    updated = AuthService.update_me(db, current_user, payload)
    return UserResponse.model_validate(updated).model_copy(
        update={
            "status_code": status.HTTP_200_OK,
            "message": "User profile updated successfully.",
        }
    )


@router.post(
    "/change-password",
    response_model=MessageResponse,
    summary="Change current user's password",
)
def change_password(
    payload: ChangePasswordRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[Session, Depends(get_db)],
) -> MessageResponse:
    """Change the authenticated user's password after verifying the current one."""
    AuthService.change_password(db, current_user, payload)
    return MessageResponse(message="Password updated successfully.")


@router.post(
    "/forgot-password",
    response_model=ForgotPasswordResponse,
    summary="Request a password-reset OTP via email",
)
def forgot_password(
    payload: ForgotPasswordRequest,
    db: Annotated[Session, Depends(get_db)],
) -> ForgotPasswordResponse:
    """Generate and send a one-time password for password recovery."""
    return PasswordResetService.forgot_password(db, payload)


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    summary="Reset password using a verified reset token",
)
def reset_password(
    payload: ResetPasswordRequest,
    db: Annotated[Session, Depends(get_db)],
) -> MessageResponse:
    """Complete password recovery by setting a new password."""
    return PasswordResetService.reset_password(db, payload)


@router.post(
    "/send-otp",
    response_model=SendOTPResponse,
    summary="Send OTP for account, two-factor, or password-reset verification",
)
def send_otp(
    payload: SendOTPRequest,
    db: Annotated[Session, Depends(get_db)],
) -> SendOTPResponse:
    """Generate and send an OTP for one of: account_verification, two_factor, password_reset."""
    return VerificationService.send_otp(db, payload)


@router.post(
    "/verify-otp",
    response_model=VerifyOTPResponse,
    summary="Verify OTP for account, two-factor, or password-reset verification",
)
def verify_otp(
    payload: VerifyOTPRequest,
    db: Annotated[Session, Depends(get_db)],
) -> VerifyOTPResponse:
    """Verify an OTP according to its purpose."""
    return VerificationService.verify_otp(db, payload)


@router.post(
    "/2fa/enable",
    response_model=TwoFactorStatusResponse,
    summary="Enable two-factor authentication for the current user",
)
def enable_two_factor(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[Session, Depends(get_db)],
) -> TwoFactorStatusResponse:
    """Enable email OTP two-factor authentication on login."""
    return AuthService.enable_two_factor(db, current_user)


@router.post(
    "/2fa/disable",
    response_model=TwoFactorStatusResponse,
    summary="Disable two-factor authentication for the current user",
)
def disable_two_factor(
    payload: TwoFactorDisableRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[Session, Depends(get_db)],
) -> TwoFactorStatusResponse:
    """Disable two-factor authentication after confirming current password."""
    return AuthService.disable_two_factor(db, current_user, payload)


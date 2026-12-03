import jwt
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import decode_token, get_password_hash, verify_password
from app.models.otp import OTPPurpose
from app.repositories.otp_repository import OTPRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import MessageResponse
from app.schemas.otp import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    ResetPasswordRequest,
    SendOTPRequest,
)
from app.services.verification_service import VerificationService


class PasswordResetService:
    """Business logic for forgot-password OTP requests and password reset completion."""

    @classmethod
    def forgot_password(
        cls,
        db: Session,
        payload: ForgotPasswordRequest,
    ) -> ForgotPasswordResponse:
        """Generate and send a password-reset OTP without leaking account existence."""
        result = VerificationService.send_otp(
            db,
            SendOTPRequest(email=payload.email, purpose=OTPPurpose.PASSWORD_RESET),
        )
        return ForgotPasswordResponse(
            message=result.message,
            debug_otp=result.debug_otp,
        )

    @classmethod
    def reset_password(
        cls,
        db: Session,
        payload: ResetPasswordRequest,
    ) -> MessageResponse:
        """Reset a user's password using a verified single-use password reset token."""
        token_exc = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired reset token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            token_data = decode_token(payload.reset_token)
        except jwt.InvalidTokenError as exc:
            raise token_exc from exc

        if token_data.get("type") != "password_reset":
            raise token_exc

        subject = token_data.get("sub")
        if subject is None:
            raise token_exc

        try:
            user_id = int(subject)
        except (TypeError, ValueError) as exc:
            raise token_exc from exc

        user = UserRepository.get_by_id(db, user_id)
        if user is None:
            raise token_exc
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive.",
            )

        if token_data.get("pwh") != user.hashed_password[-12:]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Reset token has already been used or invalidated.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if verify_password(payload.new_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password must be different from current password.",
            )

        new_hash = get_password_hash(payload.new_password)
        UserRepository.update_password(db, user, new_hash)
        OTPRepository.invalidate_active_otps(
            db,
            user.id,
            OTPPurpose.PASSWORD_RESET.value,
        )
        return MessageResponse(message="Password has been reset successfully.")

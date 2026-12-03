from datetime import datetime, timedelta, timezone

import jwt
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_password_reset_token,
    create_refresh_token,
    decode_token,
    generate_numeric_otp,
    get_password_hash,
    verify_password,
)
from app.models.otp import OTPPurpose
from app.models.user import User
from app.repositories.otp_repository import OTPRepository
from app.repositories.user_repository import UserRepository
from app.schemas.otp import (
    SendOTPRequest,
    SendOTPResponse,
    VerifyOTPRequest,
    VerifyOTPResponse,
)
from app.services.email_service import EmailService


class VerificationService:
    """Handles OTP generation and verification across all 3 verification types:
    1) account_verification, 2) two_factor, 3) password_reset.
    """

    @staticmethod
    def issue_and_send_otp(
        db: Session,
        user: User,
        purpose: OTPPurpose,
    ) -> str | None:
        """Invalidate prior active OTPs, create a fresh OTP, and email/log it.

        Returns the raw OTP only when running in DEBUG mode without SMTP configured.
        """
        OTPRepository.invalidate_active_otps(db, user.id, purpose.value)

        otp_code = generate_numeric_otp(settings.OTP_LENGTH)
        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=settings.OTP_EXPIRE_MINUTES
        )
        OTPRepository.create(
            db,
            user_id=user.id,
            code_hash=get_password_hash(otp_code),
            purpose=purpose.value,
            expires_at=expires_at,
        )

        sent_via_smtp = EmailService.send_otp_email(
            to_email=user.email,
            otp_code=otp_code,
            purpose=purpose.value,
        )
        return otp_code if (settings.DEBUG and not sent_via_smtp) else None

    @classmethod
    def send_otp(cls, db: Session, payload: SendOTPRequest) -> SendOTPResponse:
        """Send or resend an OTP for account, 2FA, or password-reset verification."""
        generic_message = (
            "If an account with that email exists, a verification OTP has been sent."
        )
        user = UserRepository.get_by_email(db, payload.email)
        if user is None or not user.is_active:
            return SendOTPResponse(
                message=generic_message,
                purpose=payload.purpose,
                debug_otp=None,
            )

        if (
            payload.purpose == OTPPurpose.ACCOUNT_VERIFICATION
            and user.is_verified
        ):
            return SendOTPResponse(
                message="Account is already verified.",
                purpose=payload.purpose,
                debug_otp=None,
            )

        debug_otp = cls.issue_and_send_otp(db, user, payload.purpose)
        return SendOTPResponse(
            message=generic_message,
            purpose=payload.purpose,
            debug_otp=debug_otp,
        )

    @staticmethod
    def _validate_two_factor_token(token: str, expected_user_id: int) -> None:
        token_exc = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired two-factor token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            token_data = decode_token(token)
        except jwt.InvalidTokenError as exc:
            raise token_exc from exc

        if token_data.get("type") != "2fa_pending":
            raise token_exc

        subject = token_data.get("sub")
        try:
            subject_id = int(subject)  # type: ignore[arg-type]
        except (TypeError, ValueError) as exc:
            raise token_exc from exc

        if subject_id != expected_user_id:
            raise token_exc

    @classmethod
    def verify_otp(cls, db: Session, payload: VerifyOTPRequest) -> VerifyOTPResponse:
        """Verify an active OTP for account, two-factor, or password-reset verification."""
        user = UserRepository.get_by_email(db, payload.email)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired OTP.",
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive.",
            )

        if (
            payload.purpose == OTPPurpose.TWO_FACTOR
            and payload.two_factor_token is not None
        ):
            cls._validate_two_factor_token(payload.two_factor_token, user.id)

        otp_record = OTPRepository.get_latest_active(
            db,
            user.id,
            payload.purpose.value,
        )
        if otp_record is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired OTP.",
            )

        expires_at = otp_record.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at <= datetime.now(timezone.utc):
            OTPRepository.mark_used(db, otp_record)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OTP has expired. Please request a new one.",
            )

        if not verify_password(payload.otp, otp_record.code_hash):
            updated = OTPRepository.increment_attempts(
                db,
                otp_record,
                settings.OTP_MAX_ATTEMPTS,
            )
            if updated.is_used:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Maximum OTP attempts exceeded. Please request a new OTP.",
                )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid OTP code.",
            )

        OTPRepository.mark_used(db, otp_record)

        if payload.purpose == OTPPurpose.ACCOUNT_VERIFICATION:
            UserRepository.mark_verified(db, user)
            return VerifyOTPResponse(
                message="Account verified successfully.",
                purpose=payload.purpose,
                verified=True,
            )

        if payload.purpose == OTPPurpose.TWO_FACTOR:
            if payload.two_factor_token is not None:
                access_token = create_access_token(
                    subject=user.id,
                    extra_claims={"role": user.role},
                )
                refresh_token = create_refresh_token(subject=user.id)
                return VerifyOTPResponse(
                    message="Two-factor verification successful.",
                    purpose=payload.purpose,
                    verified=True,
                    access_token=access_token,
                    refresh_token=refresh_token,
                )
            return VerifyOTPResponse(
                message="Two-factor OTP verified successfully.",
                purpose=payload.purpose,
                verified=True,
            )

        reset_token = create_password_reset_token(
            subject=user.id,
            password_fingerprint=user.hashed_password[-12:],
        )
        return VerifyOTPResponse(
            message="OTP verified successfully.",
            purpose=payload.purpose,
            verified=True,
            reset_token=reset_token,
        )

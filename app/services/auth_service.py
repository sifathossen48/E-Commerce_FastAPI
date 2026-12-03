import jwt
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    create_two_factor_token,
    decode_token,
    get_password_hash,
    verify_password,
)
from app.models.otp import OTPPurpose
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import ChangePasswordRequest, LoginResponse, TokenResponse
from app.schemas.otp import TwoFactorDisableRequest, TwoFactorStatusResponse
from app.schemas.user import UserCreate, UserUpdate
from app.services.verification_service import VerificationService


class AuthService:
    """Business logic for user registration, login, 2FA, token refresh, and profile updates."""

    @staticmethod
    def _issue_tokens(user: User) -> TokenResponse:
        access_token = create_access_token(
            subject=user.id,
            extra_claims={"role": user.role},
        )
        refresh_token = create_refresh_token(subject=user.id)
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )

    @classmethod
    def register(cls, db: Session, payload: UserCreate) -> User:
        """Register a new customer account and dispatch an account-verification OTP."""
        existing = UserRepository.get_by_email(db, payload.email)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists.",
            )

        hashed_password = get_password_hash(payload.password)
        user = UserRepository.create(
            db,
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=hashed_password,
        )
        VerificationService.issue_and_send_otp(
            db,
            user,
            OTPPurpose.ACCOUNT_VERIFICATION,
        )
        return user

    @classmethod
    def authenticate(cls, db: Session, email: str, password: str) -> User:
        """Validate user credentials and ensure the account is active."""
        user = UserRepository.get_by_email(db, email)
        if user is None or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive.",
            )
        if settings.REQUIRE_ACCOUNT_VERIFICATION and not user.is_verified:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is not verified. Please verify your email OTP first.",
            )
        return user

    @classmethod
    def login(cls, db: Session, email: str, password: str) -> LoginResponse:
        """Authenticate a user and either issue tokens or initiate a 2FA OTP challenge."""
        user = cls.authenticate(db, email, password)
        if user.two_factor_enabled:
            debug_otp = VerificationService.issue_and_send_otp(
                db,
                user,
                OTPPurpose.TWO_FACTOR,
            )
            two_factor_token = create_two_factor_token(subject=user.id)
            return LoginResponse(
                requires_2fa=True,
                two_factor_token=two_factor_token,
                message="Two-factor verification required. OTP sent to your email.",
                debug_otp=debug_otp,
            )

        tokens = cls._issue_tokens(user)
        return LoginResponse(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            token_type=tokens.token_type,
            requires_2fa=False,
            message="Login successful.",
        )

    @classmethod
    def login_oauth_form(cls, db: Session, email: str, password: str) -> TokenResponse:
        """Issue tokens for OAuth2 password form login (blocks direct bypass if 2FA is on)."""
        user = cls.authenticate(db, email, password)
        if user.two_factor_enabled:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    "Two-factor authentication is enabled. "
                    "Use /api/v1/auth/login and /api/v1/auth/verify-otp."
                ),
            )
        return cls._issue_tokens(user)

    @classmethod
    def enable_two_factor(cls, db: Session, user: User) -> TwoFactorStatusResponse:
        """Enable two-factor authentication for the authenticated user."""
        if user.two_factor_enabled:
            return TwoFactorStatusResponse(
                message="Two-factor authentication is already enabled.",
                two_factor_enabled=True,
            )
        UserRepository.set_two_factor(db, user, True)
        return TwoFactorStatusResponse(
            message="Two-factor authentication enabled successfully.",
            two_factor_enabled=True,
        )

    @classmethod
    def disable_two_factor(
        cls,
        db: Session,
        user: User,
        payload: TwoFactorDisableRequest,
    ) -> TwoFactorStatusResponse:
        """Disable two-factor authentication after verifying current password."""
        if not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password is incorrect.",
            )
        UserRepository.set_two_factor(db, user, False)
        return TwoFactorStatusResponse(
            message="Two-factor authentication disabled successfully.",
            two_factor_enabled=False,
        )

    @classmethod
    def refresh_tokens(cls, db: Session, refresh_token: str) -> TokenResponse:
        """Validate a refresh token and issue a fresh access/refresh token pair."""
        credentials_exc = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            payload = decode_token(refresh_token)
        except jwt.InvalidTokenError as exc:
            raise credentials_exc from exc

        if payload.get("type") != "refresh":
            raise credentials_exc

        subject = payload.get("sub")
        if subject is None:
            raise credentials_exc

        try:
            user_id = int(subject)
        except (TypeError, ValueError) as exc:
            raise credentials_exc from exc

        user = UserRepository.get_by_id(db, user_id)
        if user is None:
            raise credentials_exc
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive.",
            )
        return cls._issue_tokens(user).model_copy(
            update={"message": "Tokens refreshed successfully."}
        )

    @classmethod
    def update_me(cls, db: Session, user: User, payload: UserUpdate) -> User:
        """Update the authenticated user's profile."""
        return UserRepository.update_profile(db, user, full_name=payload.full_name)

    @classmethod
    def change_password(
        cls,
        db: Session,
        user: User,
        payload: ChangePasswordRequest,
    ) -> None:
        """Verify the current password and update it to a new password."""
        if not verify_password(payload.current_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect.",
            )
        if payload.current_password == payload.new_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password must be different from current password.",
            )
        new_hash = get_password_hash(payload.new_password)
        UserRepository.update_password(db, user, new_hash)

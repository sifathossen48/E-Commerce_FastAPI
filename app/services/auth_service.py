import jwt
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import ChangePasswordRequest, TokenResponse
from app.schemas.user import UserCreate, UserUpdate


class AuthService:
    """Business logic for user registration, login, token refresh, and profile/password updates."""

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
        """Register a new customer account if the email is not already taken."""
        existing = UserRepository.get_by_email(db, payload.email)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists.",
            )

        hashed_password = get_password_hash(payload.password)
        return UserRepository.create(
            db,
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=hashed_password,
        )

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
        return user

    @classmethod
    def login(cls, db: Session, email: str, password: str) -> TokenResponse:
        """Authenticate a user and issue access and refresh tokens."""
        user = cls.authenticate(db, email, password)
        return cls._issue_tokens(user)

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
        return cls._issue_tokens(user)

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


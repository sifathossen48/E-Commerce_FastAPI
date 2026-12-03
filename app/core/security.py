import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

password_hash = PasswordHash.recommended()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against a stored password hash."""
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a plain-text password using Argon2."""
    return password_hash.hash(password)


def _create_token(
    subject: str | int,
    token_type: str,
    expires_delta: timedelta,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": str(subject),
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_access_token(
    subject: str | int,
    expires_delta: timedelta | None = None,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    """Create a signed JWT access token."""
    delta = expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return _create_token(
        subject=subject,
        token_type="access",
        expires_delta=delta,
        extra_claims=extra_claims,
    )


def create_refresh_token(
    subject: str | int,
    expires_delta: timedelta | None = None,
) -> str:
    """Create a signed JWT refresh token."""
    delta = expires_delta or timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    return _create_token(
        subject=subject,
        token_type="refresh",
        expires_delta=delta,
    )


def create_two_factor_token(
    subject: str | int,
    expires_delta: timedelta | None = None,
) -> str:
    """Create a short-lived signed JWT token representing pending 2FA verification."""
    delta = expires_delta or timedelta(
        minutes=settings.TWO_FACTOR_TOKEN_EXPIRE_MINUTES
    )
    return _create_token(
        subject=subject,
        token_type="2fa_pending",
        expires_delta=delta,
    )


def create_password_reset_token(
    subject: str | int,
    password_fingerprint: str,
    expires_delta: timedelta | None = None,
) -> str:
    """Create a short-lived signed JWT token scoped to resetting a user's password."""
    delta = expires_delta or timedelta(
        minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES
    )
    return _create_token(
        subject=subject,
        token_type="password_reset",
        expires_delta=delta,
        extra_claims={"pwh": password_fingerprint},
    )


def generate_numeric_otp(length: int = settings.OTP_LENGTH) -> str:
    """Generate a cryptographically secure zero-padded numeric OTP code."""
    return "".join(str(secrets.randbelow(10)) for _ in range(length))


def decode_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT token, raising jwt.InvalidTokenError on failure."""
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])


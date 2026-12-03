from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.otp import OTPCode


class OTPRepository:
    """Data-access layer for OTP code persistence operations."""

    @classmethod
    def invalidate_active_otps(cls, db: Session, user_id: int, purpose: str) -> None:
        """Mark any existing unused OTPs for a user and purpose as used."""
        stmt = (
            update(OTPCode)
            .where(
                OTPCode.user_id == user_id,
                OTPCode.purpose == purpose,
                OTPCode.is_used.is_(False),
            )
            .values(is_used=True)
        )
        db.execute(stmt)
        db.commit()

    @classmethod
    def create(
        cls,
        db: Session,
        *,
        user_id: int,
        code_hash: str,
        purpose: str,
        expires_at: datetime,
    ) -> OTPCode:
        """Persist a new OTP record and return the refreshed entity."""
        otp_record = OTPCode(
            user_id=user_id,
            code_hash=code_hash,
            purpose=purpose,
            expires_at=expires_at,
        )
        db.add(otp_record)
        db.commit()
        db.refresh(otp_record)
        return otp_record

    @classmethod
    def get_latest_active(
        cls,
        db: Session,
        user_id: int,
        purpose: str,
    ) -> OTPCode | None:
        """Fetch the most recent unused OTP for a user and purpose."""
        stmt = (
            select(OTPCode)
            .where(
                OTPCode.user_id == user_id,
                OTPCode.purpose == purpose,
                OTPCode.is_used.is_(False),
            )
            .order_by(OTPCode.id.desc())
            .limit(1)
        )
        return db.scalar(stmt)

    @classmethod
    def increment_attempts(
        cls,
        db: Session,
        otp_record: OTPCode,
        max_attempts: int,
    ) -> OTPCode:
        """Increment failed verification attempts and invalidate if max reached."""
        otp_record.attempts += 1
        if otp_record.attempts >= max_attempts:
            otp_record.is_used = True
        db.add(otp_record)
        db.commit()
        db.refresh(otp_record)
        return otp_record

    @classmethod
    def mark_used(cls, db: Session, otp_record: OTPCode) -> OTPCode:
        """Mark an OTP record as consumed."""
        otp_record.is_used = True
        db.add(otp_record)
        db.commit()
        db.refresh(otp_record)
        return otp_record

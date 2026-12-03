import logging
import smtplib
from email.message import EmailMessage

from app.core.config import settings

logger = logging.getLogger("uvicorn.error")


class EmailService:
    """Handles sending transactional authentication emails (with dev log fallback)."""

    @staticmethod
    def send_otp_email(*, to_email: str, otp_code: str, purpose: str) -> bool:
        """Send an OTP code via SMTP if configured; otherwise log it for local development.

        Returns True if delivered via SMTP, False if handled via local dev logger.
        """
        subject = f"{settings.APP_NAME} - Verification Code"
        body = (
            f"Your one-time verification code for {purpose.replace('_', ' ')} is: {otp_code}\n\n"
            f"This code expires in {settings.OTP_EXPIRE_MINUTES} minutes. "
            "If you did not request this, please ignore this email."
        )

        if not settings.SMTP_HOST:
            logger.info(
                "[DEV EMAIL] To=%s | Purpose=%s | OTP=%s",
                to_email,
                purpose,
                otp_code,
            )
            return False

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = settings.SMTP_FROM_EMAIL
        msg["To"] = to_email
        msg.set_content(body)

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
            server.starttls()
            if settings.SMTP_USER:
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
        return True

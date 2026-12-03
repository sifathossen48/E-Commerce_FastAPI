from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.otp import OTPCode


def _register_user(client: TestClient, email: str, password: str = "InitialPass123") -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "full_name": "Recovery User",
            "password": password,
        },
    )
    assert response.status_code == 201


def test_forgot_password_verify_otp_and_reset_password_flow(
    client: TestClient,
) -> None:
    email = "resetflow@example.com"
    _register_user(client, email, "OldPassword123")

    forgot_resp = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": email},
    )
    assert forgot_resp.status_code == 200
    otp = forgot_resp.json()["debug_otp"]
    assert otp is not None
    assert len(otp) == settings.OTP_LENGTH

    verify_resp = client.post(
        "/api/v1/auth/verify-otp",
        json={"email": email, "otp": otp},
    )
    assert verify_resp.status_code == 200
    reset_token = verify_resp.json()["reset_token"]
    assert reset_token

    # OTP cannot be reused once verified
    reuse_otp_resp = client.post(
        "/api/v1/auth/verify-otp",
        json={"email": email, "otp": otp},
    )
    assert reuse_otp_resp.status_code == 400

    reset_resp = client.post(
        "/api/v1/auth/reset-password",
        json={"reset_token": reset_token, "new_password": "NewPassword999"},
    )
    assert reset_resp.status_code == 200

    # Reset token is single-use
    reuse_token_resp = client.post(
        "/api/v1/auth/reset-password",
        json={"reset_token": reset_token, "new_password": "AnotherPassword999"},
    )
    assert reuse_token_resp.status_code == 401

    old_login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "OldPassword123"},
    )
    assert old_login.status_code == 401

    new_login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "NewPassword999"},
    )
    assert new_login.status_code == 200


def test_forgot_password_unknown_email_does_not_leak(client: TestClient) -> None:
    resp = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "nobody@example.com"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["debug_otp"] is None
    assert "If an account with that email exists" in data["message"]


def test_verify_otp_wrong_code_and_max_attempts_lockout(
    client: TestClient,
) -> None:
    email = "lockout@example.com"
    _register_user(client, email)

    otp = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": email},
    ).json()["debug_otp"]
    wrong_otp = "000000" if otp != "000000" else "999999"

    for attempt in range(settings.OTP_MAX_ATTEMPTS):
        resp = client.post(
            "/api/v1/auth/verify-otp",
            json={"email": email, "otp": wrong_otp},
        )
        assert resp.status_code == 400
        if attempt == settings.OTP_MAX_ATTEMPTS - 1:
            assert "Maximum OTP attempts exceeded" in resp.json()["detail"]

    # Real OTP is now invalidated after max attempts
    valid_after_lock = client.post(
        "/api/v1/auth/verify-otp",
        json={"email": email, "otp": otp},
    )
    assert valid_after_lock.status_code == 400


def test_verify_otp_expired(
    client: TestClient,
    db_session: Session,
) -> None:
    email = "expired@example.com"
    _register_user(client, email)

    otp = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": email},
    ).json()["debug_otp"]

    otp_record = db_session.scalar(select(OTPCode).order_by(OTPCode.id.desc()))
    assert otp_record is not None
    otp_record.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
    db_session.commit()

    resp = client.post(
        "/api/v1/auth/verify-otp",
        json={"email": email, "otp": otp},
    )
    assert resp.status_code == 400
    assert "expired" in resp.json()["detail"].lower()


def test_reset_password_rejects_access_token_and_same_password(
    client: TestClient,
) -> None:
    email = "tokencheck@example.com"
    _register_user(client, email, "CurrentPass123")

    login_tokens = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "CurrentPass123"},
    ).json()

    bad_token_resp = client.post(
        "/api/v1/auth/reset-password",
        json={
            "reset_token": login_tokens["access_token"],
            "new_password": "BrandNewPassword123",
        },
    )
    assert bad_token_resp.status_code == 401

    otp = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": email},
    ).json()["debug_otp"]
    reset_token = client.post(
        "/api/v1/auth/verify-otp",
        json={"email": email, "otp": otp},
    ).json()["reset_token"]

    same_pw_resp = client.post(
        "/api/v1/auth/reset-password",
        json={"reset_token": reset_token, "new_password": "CurrentPass123"},
    )
    assert same_pw_resp.status_code == 400


def test_resend_forgot_password_invalidates_previous_otp(
    client: TestClient,
) -> None:
    email = "resend@example.com"
    _register_user(client, email)

    otp1 = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": email},
    ).json()["debug_otp"]
    otp2 = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": email},
    ).json()["debug_otp"]

    first_try = client.post(
        "/api/v1/auth/verify-otp",
        json={"email": email, "otp": otp1},
    )
    assert first_try.status_code == 400

    second_try = client.post(
        "/api/v1/auth/verify-otp",
        json={"email": email, "otp": otp2},
    )
    assert second_try.status_code == 200
    assert second_try.json()["reset_token"]

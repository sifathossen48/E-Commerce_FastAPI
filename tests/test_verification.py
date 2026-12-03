from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text

from app.core.database import ensure_schema_updates


def _register_and_login(
    client: TestClient,
    email: str,
    password: str = "StrongPass123",
) -> dict[str, str]:
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "full_name": "Verify User",
            "password": password,
        },
    )
    assert reg.status_code == 201
    assert reg.json()["is_verified"] is False
    assert reg.json()["two_factor_enabled"] is False

    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200
    data = login.json()
    assert data["requires_2fa"] is False
    return {"Authorization": f"Bearer {data['access_token']}"}


def test_account_verification_flow(client: TestClient) -> None:
    email = "accountverify@example.com"
    headers = _register_and_login(client, email)

    send_resp = client.post(
        "/api/v1/auth/send-otp",
        json={"email": email, "purpose": "account_verification"},
    )
    assert send_resp.status_code == 200
    otp = send_resp.json()["debug_otp"]
    assert otp is not None

    verify_resp = client.post(
        "/api/v1/auth/verify-otp",
        json={
            "email": email,
            "otp": otp,
            "purpose": "account_verification",
        },
    )
    assert verify_resp.status_code == 200
    assert verify_resp.json()["verified"] is True
    assert verify_resp.json()["purpose"] == "account_verification"

    me_resp = client.get("/api/v1/auth/me", headers=headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["is_verified"] is True

    already_resp = client.post(
        "/api/v1/auth/send-otp",
        json={"email": email, "purpose": "account_verification"},
    )
    assert already_resp.status_code == 200
    assert already_resp.json()["debug_otp"] is None
    assert "already verified" in already_resp.json()["message"].lower()


def test_two_factor_verification_login_and_disable_flow(client: TestClient) -> None:
    email = "twofactor@example.com"
    password = "TwoFactorPass123"
    headers = _register_and_login(client, email, password)

    enable_resp = client.post("/api/v1/auth/2fa/enable", headers=headers)
    assert enable_resp.status_code == 200
    assert enable_resp.json()["two_factor_enabled"] is True

    # OAuth2 /token endpoint must not bypass 2FA
    form_resp = client.post(
        "/api/v1/auth/token",
        data={"username": email, "password": password},
    )
    assert form_resp.status_code == 403

    # /login returns 2FA challenge instead of access token
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login_resp.status_code == 200
    challenge = login_resp.json()
    assert challenge["requires_2fa"] is True
    assert challenge["access_token"] is None
    assert challenge["two_factor_token"] is not None
    assert challenge["debug_otp"] is not None

    # Invalid two_factor_token is rejected without consuming OTP
    bad_2fa = client.post(
        "/api/v1/auth/verify-otp",
        json={
            "email": email,
            "otp": challenge["debug_otp"],
            "purpose": "two_factor",
            "two_factor_token": "invalid.token.value",
        },
    )
    assert bad_2fa.status_code == 401

    # Valid two_factor_token + OTP issues access and refresh tokens
    ok_2fa = client.post(
        "/api/v1/auth/verify-otp",
        json={
            "email": email,
            "otp": challenge["debug_otp"],
            "purpose": "two_factor",
            "two_factor_token": challenge["two_factor_token"],
        },
    )
    assert ok_2fa.status_code == 200
    tokens = ok_2fa.json()
    assert tokens["verified"] is True
    assert tokens["access_token"] is not None
    assert tokens["refresh_token"] is not None

    new_headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    me_resp = client.get("/api/v1/auth/me", headers=new_headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["two_factor_enabled"] is True

    # Disabling 2FA requires correct password
    bad_disable = client.post(
        "/api/v1/auth/2fa/disable",
        headers=new_headers,
        json={"password": "WrongPassword"},
    )
    assert bad_disable.status_code == 400

    ok_disable = client.post(
        "/api/v1/auth/2fa/disable",
        headers=new_headers,
        json={"password": password},
    )
    assert ok_disable.status_code == 200
    assert ok_disable.json()["two_factor_enabled"] is False

    # Next login returns tokens directly
    direct_login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert direct_login.status_code == 200
    assert direct_login.json()["requires_2fa"] is False
    assert direct_login.json()["access_token"] is not None


def test_password_reset_via_send_otp_endpoint(client: TestClient) -> None:
    email = "pwreset-sendotp@example.com"
    _register_and_login(client, email, "OriginalPass123")

    send_resp = client.post(
        "/api/v1/auth/send-otp",
        json={"email": email, "purpose": "password_reset"},
    )
    assert send_resp.status_code == 200
    otp = send_resp.json()["debug_otp"]
    assert otp is not None

    verify_resp = client.post(
        "/api/v1/auth/verify-otp",
        json={"email": email, "otp": otp, "purpose": "password_reset"},
    )
    assert verify_resp.status_code == 200
    reset_token = verify_resp.json()["reset_token"]
    assert reset_token is not None

    reset_resp = client.post(
        "/api/v1/auth/reset-password",
        json={"reset_token": reset_token, "new_password": "UpdatedPass456"},
    )
    assert reset_resp.status_code == 200

    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "UpdatedPass456"},
    )
    assert login_resp.status_code == 200
    assert login_resp.json()["access_token"] is not None


def test_ensure_schema_updates_adds_missing_user_columns(tmp_path) -> None:
    db_file = tmp_path / "legacy.db"
    engine = create_engine(f"sqlite:///{db_file}")
    with engine.begin() as conn:
        conn.execute(
            text(
                "CREATE TABLE users ("
                "id INTEGER PRIMARY KEY, "
                "email VARCHAR(255) NOT NULL, "
                "full_name VARCHAR(100) NOT NULL, "
                "hashed_password VARCHAR(255) NOT NULL, "
                "role VARCHAR(20) NOT NULL, "
                "is_active BOOLEAN NOT NULL, "
                "created_at DATETIME NOT NULL, "
                "updated_at DATETIME NOT NULL)"
            )
        )

    ensure_schema_updates(engine)
    cols = {col["name"] for col in inspect(engine).get_columns("users")}
    assert "is_verified" in cols
    assert "two_factor_enabled" in cols
    engine.dispose()

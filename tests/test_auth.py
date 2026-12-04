from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_refresh_token
from app.models.user import User


def test_root_and_health_check(client: TestClient) -> None:
    root_resp = client.get("/")
    assert root_resp.status_code == 200
    assert root_resp.json()["success"] is True
    assert root_resp.json()["status_code"] == 200
    assert root_resp.json()["docs"] == "/docs"
    assert root_resp.json()["admin"] == "/admin"

    fav_resp = client.get("/favicon.ico")
    assert fav_resp.status_code == 204

    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "success": True,
        "status_code": 200,
        "status": "ok",
        "message": "Service is healthy.",
    }


def test_register_success(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "Alice@Example.com",
            "full_name": "Alice Smith",
            "password": "StrongPassword123",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["status_code"] == 201
    assert data["message"] == "User registered successfully."
    assert data["email"] == "alice@example.com"
    assert data["full_name"] == "Alice Smith"
    assert data["role"] == "customer"
    assert data["is_active"] is True
    assert "hashed_password" not in data
    assert "password" not in data


def test_register_duplicate_email(client: TestClient) -> None:
    payload = {
        "email": "bob@example.com",
        "full_name": "Bob Jones",
        "password": "StrongPassword123",
    }
    first = client.post("/api/v1/auth/register", json=payload)
    assert first.status_code == 201

    second = client.post(
        "/api/v1/auth/register",
        json={**payload, "email": "BOB@example.com"},
    )
    assert second.status_code == 409
    assert second.json()["success"] is False
    assert second.json()["status_code"] == 409
    assert second.json()["message"] == second.json()["detail"]


def test_login_and_me(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "user@example.com",
            "full_name": "Test User",
            "password": "SecretPassword123",
        },
    )

    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "SecretPassword123"},
    )
    assert login_resp.status_code == 200
    tokens = login_resp.json()
    assert tokens["token_type"] == "bearer"
    assert tokens["access_token"]
    assert tokens["refresh_token"]

    me_resp = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "user@example.com"


def test_oauth2_token_endpoint(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "form@example.com",
            "full_name": "Form User",
            "password": "FormPassword123",
        },
    )
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "form@example.com", "password": "FormPassword123"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_invalid_credentials(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "wrong@example.com",
            "full_name": "Wrong User",
            "password": "CorrectPassword123",
        },
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "wrong@example.com", "password": "BadPassword"},
    )
    assert response.status_code == 401


def test_refresh_token_flow_and_reject_access_token(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "refresh@example.com",
            "full_name": "Refresh User",
            "password": "RefreshPassword123",
        },
    )
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "refresh@example.com", "password": "RefreshPassword123"},
    )
    tokens = login_resp.json()

    # Access token must not be accepted on /refresh
    bad_refresh = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["access_token"]},
    )
    assert bad_refresh.status_code == 401

    # Refresh token must not be accepted on /me
    bad_me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {tokens['refresh_token']}"},
    )
    assert bad_me.status_code == 401

    # Valid refresh token returns a new token pair
    ok_refresh = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert ok_refresh.status_code == 200
    new_tokens = ok_refresh.json()
    assert new_tokens["access_token"]
    assert new_tokens["refresh_token"]


def test_update_profile_and_change_password(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "profile@example.com",
            "full_name": "Old Name",
            "password": "OldPassword123",
        },
    )
    tokens = client.post(
        "/api/v1/auth/login",
        json={"email": "profile@example.com", "password": "OldPassword123"},
    ).json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    patch_resp = client.patch(
        "/api/v1/auth/me",
        headers=headers,
        json={"full_name": "New Name"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["full_name"] == "New Name"

    pw_resp = client.post(
        "/api/v1/auth/change-password",
        headers=headers,
        json={
            "current_password": "OldPassword123",
            "new_password": "NewPassword456",
        },
    )
    assert pw_resp.status_code == 200

    old_login = client.post(
        "/api/v1/auth/login",
        json={"email": "profile@example.com", "password": "OldPassword123"},
    )
    assert old_login.status_code == 401

    new_login = client.post(
        "/api/v1/auth/login",
        json={"email": "profile@example.com", "password": "NewPassword456"},
    )
    assert new_login.status_code == 200


def test_inactive_user_blocked(client: TestClient, db_session: Session) -> None:
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "inactive@example.com",
            "full_name": "Inactive User",
            "password": "Password1234",
        },
    )
    user_id = reg.json()["id"]
    user = db_session.get(User, user_id)
    assert user is not None
    user.is_active = False
    db_session.commit()

    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "inactive@example.com", "password": "Password1234"},
    )
    assert login_resp.status_code == 403

    refresh_tok = create_refresh_token(subject=user_id)
    refresh_resp = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_tok},
    )
    assert refresh_resp.status_code == 403
    assert refresh_resp.json()["status_code"] == 403


def test_validation_and_not_found_include_status_code(client: TestClient) -> None:
    bad_payload = client.post(
        "/api/v1/auth/register",
        json={"email": "not-an-email", "full_name": "A", "password": "123"},
    )
    assert bad_payload.status_code == 422
    assert bad_payload.json()["success"] is False
    assert bad_payload.json()["status_code"] == 422
    assert bad_payload.json()["message"] == "Validation error."

    not_found = client.get("/api/v1/nonexistent-route")
    assert not_found.status_code == 404
    assert not_found.json()["success"] is False
    assert not_found.json()["status_code"] == 404


def test_every_endpoint_includes_matching_status_code(client: TestClient) -> None:
    email = "every@example.com"
    password = "StartPassword123"

    r_health = client.get("/health")
    assert r_health.json()["success"] is True
    assert r_health.json()["status_code"] == r_health.status_code == 200

    r_reg = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Every User", "password": password},
    )
    assert r_reg.json()["success"] is True
    assert r_reg.json()["status_code"] == r_reg.status_code == 201

    r_login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert r_login.json()["success"] is True
    assert r_login.json()["status_code"] == r_login.status_code == 200
    tokens = r_login.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    r_token = client.post(
        "/api/v1/auth/token",
        data={"username": email, "password": password},
    )
    assert r_token.json()["success"] is True
    assert r_token.json()["status_code"] == r_token.status_code == 200

    r_refresh = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert r_refresh.json()["success"] is True
    assert r_refresh.json()["status_code"] == r_refresh.status_code == 200

    r_me = client.get("/api/v1/auth/me", headers=headers)
    assert r_me.json()["success"] is True
    assert r_me.json()["status_code"] == r_me.status_code == 200

    r_patch = client.patch(
        "/api/v1/auth/me",
        headers=headers,
        json={"full_name": "Every Updated"},
    )
    assert r_patch.json()["success"] is True
    assert r_patch.json()["status_code"] == r_patch.status_code == 200

    r_send_otp = client.post(
        "/api/v1/auth/send-otp",
        json={"email": email, "purpose": "account_verification"},
    )
    assert r_send_otp.json()["success"] is True
    assert r_send_otp.json()["status_code"] == r_send_otp.status_code == 200

    r_verify_acc = client.post(
        "/api/v1/auth/verify-otp",
        json={
            "email": email,
            "otp": r_send_otp.json()["debug_otp"],
            "purpose": "account_verification",
        },
    )
    assert r_verify_acc.json()["success"] is True
    assert r_verify_acc.json()["status_code"] == r_verify_acc.status_code == 200

    r_enable_2fa = client.post("/api/v1/auth/2fa/enable", headers=headers)
    assert r_enable_2fa.json()["success"] is True
    assert r_enable_2fa.json()["status_code"] == r_enable_2fa.status_code == 200

    r_disable_2fa = client.post(
        "/api/v1/auth/2fa/disable",
        headers=headers,
        json={"password": password},
    )
    assert r_disable_2fa.json()["success"] is True
    assert r_disable_2fa.json()["status_code"] == r_disable_2fa.status_code == 200

    r_change_pw = client.post(
        "/api/v1/auth/change-password",
        headers=headers,
        json={"current_password": password, "new_password": "ChangedPass456"},
    )
    assert r_change_pw.json()["success"] is True
    assert r_change_pw.json()["status_code"] == r_change_pw.status_code == 200

    r_forgot = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": email},
    )
    assert r_forgot.json()["success"] is True
    assert r_forgot.json()["status_code"] == r_forgot.status_code == 200

    r_verify_reset = client.post(
        "/api/v1/auth/verify-otp",
        json={
            "email": email,
            "otp": r_forgot.json()["debug_otp"],
            "purpose": "password_reset",
        },
    )
    assert r_verify_reset.json()["success"] is True
    assert r_verify_reset.json()["status_code"] == r_verify_reset.status_code == 200

    r_reset = client.post(
        "/api/v1/auth/reset-password",
        json={
            "reset_token": r_verify_reset.json()["reset_token"],
            "new_password": "FinalPassword789",
        },
    )
    assert r_reset.json()["success"] is True
    assert r_reset.json()["status_code"] == r_reset.status_code == 200


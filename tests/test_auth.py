from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_refresh_token
from app.models.user import User


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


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


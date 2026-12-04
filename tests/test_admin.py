from fastapi.testclient import TestClient

from app.core.config import settings


def _login_headers(client: TestClient, email: str, password: str) -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_admin_panel_html_routes(client: TestClient) -> None:
    for path in ("/admin", "/admin/"):
        resp = client.get(path)
        assert resp.status_code == 200
        assert "E-Commerce Admin Panel" in resp.text


def test_non_admin_cannot_access_admin_endpoints(client: TestClient) -> None:
    email = "normalcustomer@example.com"
    password = "CustomerPass123"
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Normal Customer", "password": password},
    )
    assert reg.status_code == 201
    headers = _login_headers(client, email, password)

    for method, url in (
        ("GET", "/api/v1/admin/stats"),
        ("GET", "/api/v1/admin/users"),
        ("GET", "/api/v1/admin/otps"),
    ):
        resp = client.request(method, url, headers=headers)
        assert resp.status_code == 403
        assert resp.json()["success"] is False
        assert resp.json()["status_code"] == 403


def test_seeded_admin_dashboard_and_user_management(client: TestClient) -> None:
    admin_headers = _login_headers(
        client,
        settings.FIRST_ADMIN_EMAIL,
        settings.FIRST_ADMIN_PASSWORD,
    )

    stats = client.get("/api/v1/admin/stats", headers=admin_headers)
    assert stats.status_code == 200
    assert stats.json()["success"] is True
    assert stats.json()["status_code"] == 200
    assert stats.json()["admin_users"] >= 1

    # Create user via admin panel API
    created = client.post(
        "/api/v1/admin/users",
        headers=admin_headers,
        json={
            "email": "managed@example.com",
            "full_name": "Managed User",
            "password": "ManagedPass123",
            "role": "customer",
            "is_active": True,
            "is_verified": True,
        },
    )
    assert created.status_code == 201
    assert created.json()["success"] is True
    assert created.json()["status_code"] == 201
    user_id = created.json()["user"]["id"]

    # List & search users
    listed = client.get(
        "/api/v1/admin/users",
        headers=admin_headers,
        params={"search": "managed"},
    )
    assert listed.status_code == 200
    assert listed.json()["success"] is True
    assert listed.json()["total"] == 1
    assert listed.json()["users"][0]["email"] == "managed@example.com"

    # Get single user
    fetched = client.get(f"/api/v1/admin/users/{user_id}", headers=admin_headers)
    assert fetched.status_code == 200
    assert fetched.json()["user"]["email"] == "managed@example.com"

    # Update user role & active status
    updated = client.patch(
        f"/api/v1/admin/users/{user_id}",
        headers=admin_headers,
        json={"role": "admin", "is_active": False},
    )
    assert updated.status_code == 200
    assert updated.json()["user"]["role"] == "admin"
    assert updated.json()["user"]["is_active"] is False

    # Self-protection: admin cannot delete or demote self
    me_id = client.get("/api/v1/auth/me", headers=admin_headers).json()["id"]
    self_del = client.delete(f"/api/v1/admin/users/{me_id}", headers=admin_headers)
    assert self_del.status_code == 400
    assert self_del.json()["success"] is False

    self_demote = client.patch(
        f"/api/v1/admin/users/{me_id}",
        headers=admin_headers,
        json={"role": "customer"},
    )
    assert self_demote.status_code == 400
    assert self_demote.json()["success"] is False

    # Delete managed user
    deleted = client.delete(f"/api/v1/admin/users/{user_id}", headers=admin_headers)
    assert deleted.status_code == 200
    assert deleted.json()["success"] is True

    # OTP logs endpoint
    client.post(
        "/api/v1/auth/forgot-password",
        json={"email": settings.FIRST_ADMIN_EMAIL},
    )
    otps = client.get("/api/v1/admin/otps", headers=admin_headers)
    assert otps.status_code == 200
    assert otps.json()["success"] is True
    assert otps.json()["total"] >= 1
    assert "code_hash" not in otps.json()["otps"][0]

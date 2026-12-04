from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.services import product_service as product_service_module


def _login_headers(client: TestClient, email: str, password: str) -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def _register_and_login(
    client: TestClient,
    email: str,
    password: str = "BuyerPass123",
) -> dict[str, str]:
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Shopper", "password": password},
    )
    assert reg.status_code == 201
    return _login_headers(client, email, password)


def test_admin_create_product_and_non_admin_blocked(client: TestClient) -> None:
    buyer_headers = _register_and_login(client, "buyer1@example.com")
    admin_headers = _login_headers(
        client,
        settings.FIRST_ADMIN_EMAIL,
        settings.FIRST_ADMIN_PASSWORD,
    )

    forbidden = client.post(
        "/api/v1/products",
        headers=buyer_headers,
        json={
            "name": "Unauthorized Item",
            "category": "Electronics",
            "price": 50.0,
            "image": "https://example.com/item.jpg",
        },
    )
    assert forbidden.status_code == 403
    assert forbidden.json()["success"] is False
    assert forbidden.json()["status_code"] == 403

    # Admin creates using 'price'
    created1 = client.post(
        "/api/v1/products",
        headers=admin_headers,
        json={
            "name": "Wireless Headphones",
            "category": "Electronics",
            "price": 120.50,
            "image": "https://example.com/headphones.jpg",
            "stock": 10,
        },
    )
    assert created1.status_code == 201
    data1 = created1.json()
    assert data1["success"] is True
    assert data1["status_code"] == 201
    assert data1["product"]["name"] == "Wireless Headphones"
    assert data1["product"]["price"] == 120.50
    assert data1["product"]["image"] == "https://example.com/headphones.jpg"

    # Admin creates using 'prize' alias
    created2 = client.post(
        "/api/v1/products",
        headers=admin_headers,
        json={
            "name": "Running Shoes",
            "category": "Fashion",
            "prize": 75.00,
            "image": "https://example.com/shoes.jpg",
        },
    )
    assert created2.status_code == 201
    assert created2.json()["product"]["price"] == 75.0


def test_admin_upload_product_image(
    client: TestClient,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(product_service_module, "PRODUCT_UPLOAD_DIR", tmp_path)
    admin_headers = _login_headers(
        client,
        settings.FIRST_ADMIN_EMAIL,
        settings.FIRST_ADMIN_PASSWORD,
    )

    bad_ext = client.post(
        "/api/v1/products/upload-image",
        headers=admin_headers,
        files={"file": ("malware.exe", b"binary", "application/octet-stream")},
    )
    assert bad_ext.status_code == 400
    assert bad_ext.json()["success"] is False

    ok = client.post(
        "/api/v1/products/upload-image",
        headers=admin_headers,
        files={"file": ("shirt.png", b"fake-png-bytes", "image/png")},
    )
    assert ok.status_code == 201
    assert ok.json()["success"] is True
    assert ok.json()["status_code"] == 201
    assert ok.json()["image_url"].startswith("/uploads/products/")
    saved_files = list(tmp_path.glob("*.png"))
    assert len(saved_files) == 1


def test_product_list_and_category_price_range_filters(client: TestClient) -> None:
    admin_headers = _login_headers(
        client,
        settings.FIRST_ADMIN_EMAIL,
        settings.FIRST_ADMIN_PASSWORD,
    )

    catalog = [
        {"name": "USB-C Cable", "category": "Electronics", "price": 15.0, "image": "https://img/1.jpg"},
        {"name": "Mechanical Keyboard", "category": "Electronics", "price": 85.0, "image": "https://img/2.jpg"},
        {"name": "4K Monitor", "category": "Electronics", "price": 320.0, "image": "https://img/3.jpg"},
        {"name": "Cotton T-Shirt", "category": "Fashion", "price": 25.0, "image": "https://img/4.jpg"},
        {"name": "Winter Jacket", "category": "Fashion", "price": 140.0, "image": "https://img/5.jpg"},
    ]
    for item in catalog:
        r = client.post("/api/v1/products", headers=admin_headers, json=item)
        assert r.status_code == 201

    # All products
    all_resp = client.get("/api/v1/products")
    assert all_resp.status_code == 200
    assert all_resp.json()["success"] is True
    assert all_resp.json()["total"] == 5

    # Categories list
    cats_resp = client.get("/api/v1/products/categories")
    assert cats_resp.status_code == 200
    assert cats_resp.json()["categories"] == ["Electronics", "Fashion"]

    # Filter by category (case-insensitive)
    elec_resp = client.get("/api/v1/products", params={"category": "electronics"})
    assert elec_resp.status_code == 200
    assert elec_resp.json()["total"] == 3

    # Filter by price range
    price_resp = client.get(
        "/api/v1/products",
        params={"min_price": 20, "max_price": 150, "sort_by": "price_asc"},
    )
    assert price_resp.status_code == 200
    names = [p["name"] for p in price_resp.json()["products"]]
    assert names == ["Cotton T-Shirt", "Mechanical Keyboard", "Winter Jacket"]

    # Filter by category + price range together
    combo_resp = client.get(
        "/api/v1/products",
        params={"category": "Electronics", "min_price": 50, "max_price": 200},
    )
    assert combo_resp.status_code == 200
    assert combo_resp.json()["total"] == 1
    assert combo_resp.json()["products"][0]["name"] == "Mechanical Keyboard"

    # Invalid range min_price > max_price
    bad_range = client.get(
        "/api/v1/products",
        params={"min_price": 200, "max_price": 50},
    )
    assert bad_range.status_code == 400
    assert bad_range.json()["success"] is False
    assert bad_range.json()["status_code"] == 400


def test_user_buy_product_and_order_management(client: TestClient) -> None:
    admin_headers = _login_headers(
        client,
        settings.FIRST_ADMIN_EMAIL,
        settings.FIRST_ADMIN_PASSWORD,
    )
    buyer1_headers = _register_and_login(client, "shopper1@example.com")
    buyer2_headers = _register_and_login(client, "shopper2@example.com")

    p1 = client.post(
        "/api/v1/products",
        headers=admin_headers,
        json={
            "name": "Smart Watch",
            "category": "Electronics",
            "price": 150.0,
            "image": "https://img/watch.jpg",
            "stock": 5,
        },
    ).json()["product"]

    p2 = client.post(
        "/api/v1/products",
        headers=admin_headers,
        json={
            "name": "Leather Wallet",
            "category": "Accessories",
            "price": 40.0,
            "image": "https://img/wallet.jpg",
            "stock": 10,
        },
    ).json()["product"]

    # Single-product quick buy
    buy_resp = client.post(
        "/api/v1/orders/buy",
        headers=buyer1_headers,
        json={
            "product_id": p1["id"],
            "quantity": 2,
            "shipping_address": "Dhaka, Bangladesh",
        },
    )
    assert buy_resp.status_code == 201
    order1 = buy_resp.json()
    assert order1["success"] is True
    assert order1["status_code"] == 201
    assert order1["order"]["total_amount"] == 300.0
    assert order1["order"]["status"] == "confirmed"
    assert order1["order"]["items"][0]["product_name"] == "Smart Watch"

    # Stock deducted from 5 -> 3
    p1_after = client.get(f"/api/v1/products/{p1['id']}").json()["product"]
    assert p1_after["stock"] == 3

    # Insufficient stock rejected
    too_many = client.post(
        "/api/v1/orders/buy",
        headers=buyer1_headers,
        json={"product_id": p1["id"], "quantity": 4},
    )
    assert too_many.status_code == 400
    assert too_many.json()["success"] is False

    # Multi-item order
    multi_resp = client.post(
        "/api/v1/orders",
        headers=buyer1_headers,
        json={
            "items": [
                {"product_id": p1["id"], "quantity": 1},
                {"product_id": p2["id"], "quantity": 2},
            ],
            "shipping_address": "Chattogram, Bangladesh",
        },
    )
    assert multi_resp.status_code == 201
    order2_id = multi_resp.json()["order"]["id"]
    assert multi_resp.json()["order"]["total_amount"] == 230.0

    # Buyer1 can list own orders; Buyer2 cannot view Buyer1's order
    my_orders = client.get("/api/v1/orders", headers=buyer1_headers)
    assert my_orders.status_code == 200
    assert my_orders.json()["total"] == 2

    forbidden_order = client.get(f"/api/v1/orders/{order2_id}", headers=buyer2_headers)
    assert forbidden_order.status_code == 403
    assert forbidden_order.json()["success"] is False

    # Admin lists all orders & cancels order2 -> stock restored
    all_orders = client.get("/api/v1/orders/admin/all", headers=admin_headers)
    assert all_orders.status_code == 200
    assert all_orders.json()["total"] == 2

    cancel_resp = client.patch(
        f"/api/v1/orders/admin/{order2_id}/status",
        headers=admin_headers,
        json={"status": "cancelled"},
    )
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["order"]["status"] == "cancelled"

    p1_restored = client.get(f"/api/v1/products/{p1['id']}").json()["product"]
    assert p1_restored["stock"] == 3

    # Admin dashboard stats include products and orders
    stats = client.get("/api/v1/admin/stats", headers=admin_headers).json()
    assert stats["total_products"] == 2
    assert stats["total_orders"] == 2

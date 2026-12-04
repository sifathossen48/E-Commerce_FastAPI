from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text

from app.core.config import settings
from app.core.database import ensure_schema_updates


def _login_headers(client: TestClient, email: str, password: str) -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_admin_create_category_and_non_admin_blocked(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "catbuyer@example.com",
            "full_name": "Cat Buyer",
            "password": "BuyerPass123",
        },
    )
    buyer_headers = _login_headers(client, "catbuyer@example.com", "BuyerPass123")
    admin_headers = _login_headers(
        client,
        settings.FIRST_ADMIN_EMAIL,
        settings.FIRST_ADMIN_PASSWORD,
    )

    forbidden = client.post(
        "/api/v1/categories",
        headers=buyer_headers,
        json={"name": "Electronics"},
    )
    assert forbidden.status_code == 403
    assert forbidden.json()["success"] is False

    created = client.post(
        "/api/v1/categories",
        headers=admin_headers,
        json={"name": "Home Appliances", "description": "Kitchen and home gear"},
    )
    assert created.status_code == 201
    data = created.json()
    assert data["success"] is True
    assert data["status_code"] == 201
    assert data["category"]["name"] == "Home Appliances"
    assert data["category"]["slug"] == "home-appliances"

    dup = client.post(
        "/api/v1/categories",
        headers=admin_headers,
        json={"name": "home appliances"},
    )
    assert dup.status_code == 409
    assert dup.json()["success"] is False


def test_category_product_relationship_and_sync(client: TestClient) -> None:
    admin_headers = _login_headers(
        client,
        settings.FIRST_ADMIN_EMAIL,
        settings.FIRST_ADMIN_PASSWORD,
    )

    cat_resp = client.post(
        "/api/v1/categories",
        headers=admin_headers,
        json={"name": "Gaming Gear", "description": "Mice, keyboards, headsets"},
    )
    assert cat_resp.status_code == 201
    cat_id = cat_resp.json()["category"]["id"]

    # Invalid category_id rejected
    bad_prod = client.post(
        "/api/v1/products",
        headers=admin_headers,
        json={
            "name": "Ghost Product",
            "category_id": 99999,
            "price": 19.99,
        },
    )
    assert bad_prod.status_code == 404
    assert bad_prod.json()["success"] is False

    # Create product linked by category_id
    prod_resp = client.post(
        "/api/v1/products",
        headers=admin_headers,
        json={
            "name": "Gaming Mouse",
            "category_id": cat_id,
            "price": 59.99,
            "image": "https://img/mouse.jpg",
        },
    )
    assert prod_resp.status_code == 201
    prod = prod_resp.json()["product"]
    assert prod["category_id"] == cat_id
    assert prod["category"] == "Gaming Gear"
    assert prod["category_detail"]["id"] == cat_id
    assert prod["category_detail"]["slug"] == "gaming-gear"

    # Filter products by category_id
    by_id = client.get("/api/v1/products", params={"category_id": cat_id})
    assert by_id.status_code == 200
    assert by_id.json()["total"] == 1
    assert by_id.json()["products"][0]["name"] == "Gaming Mouse"

    # Category detail shows product_count = 1
    cat_detail = client.get(f"/api/v1/categories/{cat_id}")
    assert cat_detail.status_code == 200
    assert cat_detail.json()["category"]["product_count"] == 1

    # Renaming category syncs linked product's category name
    renamed = client.patch(
        f"/api/v1/categories/{cat_id}",
        headers=admin_headers,
        json={"name": "Pro Gaming"},
    )
    assert renamed.status_code == 200
    assert renamed.json()["category"]["slug"] == "pro-gaming"

    prod_after_rename = client.get(f"/api/v1/products/{prod['id']}").json()["product"]
    assert prod_after_rename["category"] == "Pro Gaming"
    assert prod_after_rename["category_detail"]["name"] == "Pro Gaming"

    # Admin stats reflect total_categories
    stats = client.get("/api/v1/admin/stats", headers=admin_headers).json()
    assert stats["total_categories"] == 1

    # Deleting category detaches product (category_id -> None) without deleting product
    deleted = client.delete(f"/api/v1/categories/{cat_id}", headers=admin_headers)
    assert deleted.status_code == 200
    assert deleted.json()["success"] is True

    prod_after_delete = client.get(f"/api/v1/products/{prod['id']}").json()["product"]
    assert prod_after_delete["category_id"] is None
    assert prod_after_delete["category_detail"] is None


def test_ensure_schema_updates_adds_category_id_to_products(tmp_path) -> None:
    db_file = tmp_path / "legacy_products.db"
    engine = create_engine(f"sqlite:///{db_file}")
    with engine.begin() as conn:
        conn.execute(
            text(
                "CREATE TABLE categories ("
                "id INTEGER PRIMARY KEY, "
                "name VARCHAR(100) NOT NULL, "
                "slug VARCHAR(120) NOT NULL)"
            )
        )
        conn.execute(
            text(
                "CREATE TABLE products ("
                "id INTEGER PRIMARY KEY, "
                "name VARCHAR(150) NOT NULL, "
                "category VARCHAR(100) NOT NULL, "
                "price NUMERIC(10, 2) NOT NULL)"
            )
        )

    ensure_schema_updates(engine)
    cols = {col["name"] for col in inspect(engine).get_columns("products")}
    assert "category_id" in cols
    engine.dispose()

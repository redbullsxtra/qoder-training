NEW_PRODUCT = {
    "sku": "SEA-001", "name": "White Shrimp", "category": "seafood", "unit": "kg",
    "price_thb": 250.0, "shelf_life_days": 4, "storage_type": "chilled",
}


def test_list_products(client, admin_headers, sample_data):
    resp = client.get("/api/products", headers=admin_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_search_products(client, admin_headers, sample_data):
    resp = client.get("/api/products", params={"q": "chicken"}, headers=admin_headers)
    assert resp.status_code == 200
    assert [p["sku"] for p in resp.json()] == ["CHK-001"]


def test_filter_products_by_category(client, admin_headers, sample_data):
    resp = client.get("/api/products", params={"category": "frozen_food"}, headers=admin_headers)
    assert [p["sku"] for p in resp.json()] == ["FRZ-001"]


def test_products_require_auth(client, sample_data):
    assert client.get("/api/products").status_code == 401


def test_admin_create_product(client, admin_headers, sample_data):
    resp = client.post("/api/products", json=NEW_PRODUCT, headers=admin_headers)
    assert resp.status_code == 201
    assert resp.json()["sku"] == "SEA-001"


def test_manager_cannot_create_product(client, manager_headers, sample_data):
    resp = client.post("/api/products", json=NEW_PRODUCT, headers=manager_headers)
    assert resp.status_code == 403


def test_duplicate_sku_rejected(client, admin_headers, sample_data):
    resp = client.post("/api/products", json={**NEW_PRODUCT, "sku": "CHK-001"}, headers=admin_headers)
    assert resp.status_code == 409


def test_invalid_category_rejected(client, admin_headers, sample_data):
    resp = client.post("/api/products", json={**NEW_PRODUCT, "category": "toys"}, headers=admin_headers)
    assert resp.status_code == 422


def test_update_product(client, admin_headers, sample_data):
    pid = sample_data["product1"].id
    resp = client.put(f"/api/products/{pid}", json={"price_thb": 105.5}, headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["price_thb"] == 105.5


def test_delete_product_with_batches_rejected(client, admin_headers, sample_data):
    pid = sample_data["product1"].id
    resp = client.delete(f"/api/products/{pid}", headers=admin_headers)
    assert resp.status_code == 409


def test_delete_unused_product(client, admin_headers, sample_data):
    created = client.post("/api/products", json=NEW_PRODUCT, headers=admin_headers).json()
    resp = client.delete(f"/api/products/{created['id']}", headers=admin_headers)
    assert resp.status_code == 204
    assert client.get(f"/api/products/{created['id']}", headers=admin_headers).status_code == 404


def test_get_missing_product(client, admin_headers, sample_data):
    assert client.get("/api/products/9999", headers=admin_headers).status_code == 404
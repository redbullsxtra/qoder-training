from datetime import date, timedelta

TODAY = date.today()

NEW_BATCH = {
    "product_id": None,  # filled per test
    "store_id": None,
    "quantity": 30,
    "unit_cost_thb": 55.0,
    "manufacture_date": TODAY.isoformat(),
    "expiry_date": (TODAY + timedelta(days=6)).isoformat(),
    "received_date": TODAY.isoformat(),
    "status": "in_stock",
}


def _payload(sample_data, store="store1", **overrides):
    return {
        **NEW_BATCH,
        "product_id": sample_data["product1"].id,
        "store_id": sample_data[store].id,
        **overrides,
    }


def test_list_batches_paginated(client, admin_headers, sample_data):
    resp = client.get("/api/inventory", headers=admin_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 2
    assert len(body["items"]) == 2
    item = body["items"][0]
    assert item["product"]["sku"]
    assert item["store"]["code"]


def test_search_batches_by_product_name(client, admin_headers, sample_data):
    resp = client.get("/api/inventory", params={"q": "nuggets"}, headers=admin_headers)
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["batch_code"] == "B-TEST-0002"


def test_filter_batches_by_store_and_category(client, admin_headers, sample_data):
    resp = client.get(
        "/api/inventory",
        params={"store_id": sample_data["store1"].id, "category": "fresh_chicken"},
        headers=admin_headers,
    )
    assert resp.json()["total"] == 1


def test_filter_batches_by_expiry_range(client, admin_headers, sample_data):
    resp = client.get(
        "/api/inventory",
        params={"expiry_to": (TODAY + timedelta(days=10)).isoformat()},
        headers=admin_headers,
    )
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["batch_code"] == "B-TEST-0001"


def test_filter_batches_by_status(client, admin_headers, sample_data):
    resp = client.get("/api/inventory", params={"status": "sold_out"}, headers=admin_headers)
    assert resp.json()["total"] == 0


def test_admin_create_batch(client, admin_headers, sample_data):
    resp = client.post("/api/inventory", json=_payload(sample_data), headers=admin_headers)
    assert resp.status_code == 201
    assert resp.json()["batch_code"].startswith("B-")


def test_manager_create_batch_own_store(client, manager_headers, sample_data):
    resp = client.post("/api/inventory", json=_payload(sample_data), headers=manager_headers)
    assert resp.status_code == 201


def test_manager_cannot_create_batch_other_store(client, manager_headers, sample_data):
    resp = client.post("/api/inventory", json=_payload(sample_data, store="store2"), headers=manager_headers)
    assert resp.status_code == 403


def test_manager_cannot_update_other_store_batch(client, manager_headers, sample_data):
    bid = sample_data["batch2"].id
    resp = client.put(f"/api/inventory/{bid}", json={"quantity": 5}, headers=manager_headers)
    assert resp.status_code == 403


def test_manager_update_own_store_batch(client, manager_headers, sample_data):
    bid = sample_data["batch1"].id
    resp = client.put(f"/api/inventory/{bid}", json={"quantity": 42}, headers=manager_headers)
    assert resp.status_code == 200
    assert resp.json()["quantity"] == 42


def test_expiry_before_manufacture_rejected(client, admin_headers, sample_data):
    payload = _payload(sample_data, expiry_date=(TODAY - timedelta(days=1)).isoformat())
    resp = client.post("/api/inventory", json=payload, headers=admin_headers)
    assert resp.status_code == 422


def test_received_before_manufacture_rejected(client, admin_headers, sample_data):
    payload = _payload(sample_data, received_date=(TODAY - timedelta(days=1)).isoformat())
    resp = client.post("/api/inventory", json=payload, headers=admin_headers)
    assert resp.status_code == 422


def test_invalid_status_rejected(client, admin_headers, sample_data):
    resp = client.post("/api/inventory", json=_payload(sample_data, status="expired"), headers=admin_headers)
    assert resp.status_code == 422


def test_unknown_product_rejected(client, admin_headers, sample_data):
    resp = client.post("/api/inventory", json=_payload(sample_data, product_id=9999), headers=admin_headers)
    assert resp.status_code == 422


def test_duplicate_batch_code_rejected(client, admin_headers, sample_data):
    payload = _payload(sample_data, batch_code="B-TEST-0001")
    resp = client.post("/api/inventory", json=payload, headers=admin_headers)
    assert resp.status_code == 409


def test_delete_batch(client, admin_headers, sample_data):
    bid = sample_data["batch1"].id
    assert client.delete(f"/api/inventory/{bid}", headers=admin_headers).status_code == 204
    assert client.get(f"/api/inventory/{bid}", headers=admin_headers).status_code == 404


def test_inventory_requires_auth(client, sample_data):
    assert client.get("/api/inventory").status_code == 401
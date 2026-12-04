NEW_STORE = {
    "code": "PKT02", "name": "Test Store Phuket", "province": "Phuket", "region": "South",
}


def test_list_stores(client, admin_headers, sample_data):
    resp = client.get("/api/stores", headers=admin_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_search_stores_by_province(client, admin_headers, sample_data):
    resp = client.get("/api/stores", params={"q": "Chiang"}, headers=admin_headers)
    assert [s["code"] for s in resp.json()] == ["CNX01"]


def test_filter_stores_by_region(client, admin_headers, sample_data):
    resp = client.get("/api/stores", params={"region": "Central"}, headers=admin_headers)
    assert [s["code"] for s in resp.json()] == ["BKK01"]


def test_admin_create_store(client, admin_headers, sample_data):
    resp = client.post("/api/stores", json=NEW_STORE, headers=admin_headers)
    assert resp.status_code == 201
    assert resp.json()["code"] == "PKT02"


def test_manager_cannot_create_store(client, manager_headers, sample_data):
    assert client.post("/api/stores", json=NEW_STORE, headers=manager_headers).status_code == 403


def test_duplicate_store_code_rejected(client, admin_headers, sample_data):
    resp = client.post("/api/stores", json={**NEW_STORE, "code": "BKK01"}, headers=admin_headers)
    assert resp.status_code == 409


def test_update_store(client, admin_headers, sample_data):
    sid = sample_data["store1"].id
    resp = client.put(f"/api/stores/{sid}", json={"manager_name": "New Manager"}, headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["manager_name"] == "New Manager"


def test_delete_store_with_batches_rejected(client, admin_headers, sample_data):
    sid = sample_data["store1"].id
    assert client.delete(f"/api/stores/{sid}", headers=admin_headers).status_code == 409


def test_delete_unused_store(client, admin_headers, sample_data):
    created = client.post("/api/stores", json=NEW_STORE, headers=admin_headers).json()
    assert client.delete(f"/api/stores/{created['id']}", headers=admin_headers).status_code == 204
def test_dashboard_summary(client, admin_headers, sample_data):
    resp = client.get("/api/dashboard/summary", headers=admin_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_products"] == 2
    assert body["total_stores"] == 2
    assert body["total_batches"] == 2
    assert body["total_units"] == 150
    assert body["total_inventory_value_thb"] == 50 * 60.0 + 100 * 80.0
    assert body["batches_by_category"]["fresh_chicken"] == 1
    assert body["units_by_category"]["frozen_food"] == 100
    assert len(body["batches_by_store"]) == 2
    assert len(body["recent_batches"]) == 2


def test_dashboard_requires_auth(client, sample_data):
    assert client.get("/api/dashboard/summary").status_code == 401


def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
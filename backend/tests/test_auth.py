def test_login_success(client, sample_data):
    resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["role"] == "admin"
    assert body["access_token"]


def test_login_wrong_password(client, sample_data):
    resp = client.post("/api/auth/login", json={"username": "admin", "password": "wrong"})
    assert resp.status_code == 401


def test_login_unknown_user(client, sample_data):
    resp = client.post("/api/auth/login", json={"username": "ghost", "password": "x"})
    assert resp.status_code == 401


def test_me_requires_token(client, sample_data):
    assert client.get("/api/auth/me").status_code == 401


def test_me_returns_user(client, admin_headers):
    resp = client.get("/api/auth/me", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["username"] == "admin"


def test_invalid_token_rejected(client, sample_data):
    resp = client.get("/api/auth/me", headers={"Authorization": "Bearer not-a-token"})
    assert resp.status_code == 401


def test_admin_can_create_user(client, admin_headers, sample_data):
    resp = client.post(
        "/api/auth/users",
        headers=admin_headers,
        json={
            "username": "manager.cnx", "password": "secret123", "full_name": "CNX Manager",
            "role": "store_manager", "store_id": sample_data["store2"].id,
        },
    )
    assert resp.status_code == 201
    assert resp.json()["role"] == "store_manager"


def test_manager_cannot_create_user(client, manager_headers, sample_data):
    resp = client.post(
        "/api/auth/users",
        headers=manager_headers,
        json={"username": "x", "password": "secret123", "full_name": "X", "role": "admin"},
    )
    assert resp.status_code == 403


def test_duplicate_username_rejected(client, admin_headers, sample_data):
    resp = client.post(
        "/api/auth/users",
        headers=admin_headers,
        json={"username": "admin", "password": "secret123", "full_name": "Dup", "role": "admin"},
    )
    assert resp.status_code == 409
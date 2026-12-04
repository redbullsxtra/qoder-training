import os
import sys
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.auth import hash_password  # noqa: E402
from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import InventoryBatch, Product, Store, User  # noqa: E402

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture()
def db():
    Base.metadata.create_all(bind=engine)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def sample_data(db):
    today = date.today()
    store1 = Store(code="BKK01", name="Test Store Bangkok", province="Bangkok", region="Central")
    store2 = Store(code="CNX01", name="Test Store Chiang Mai", province="Chiang Mai", region="North")
    product1 = Product(
        sku="CHK-001", name="Chicken Breast", category="fresh_chicken", unit="kg",
        price_thb=95.0, shelf_life_days=6, storage_type="chilled",
    )
    product2 = Product(
        sku="FRZ-001", name="Frozen Nuggets", category="frozen_food", unit="pack",
        price_thb=120.0, shelf_life_days=270, storage_type="frozen",
    )
    db.add_all([store1, store2, product1, product2])
    db.flush()

    admin = User(username="admin", password_hash=hash_password("admin123"),
                 full_name="Admin", role="admin")
    manager = User(username="manager.bkk", password_hash=hash_password("manager123"),
                   full_name="Manager", role="store_manager", store_id=store1.id)
    db.add_all([admin, manager])

    batch1 = InventoryBatch(
        batch_code="B-TEST-0001", product_id=product1.id, store_id=store1.id,
        quantity=50, unit_cost_thb=60.0,
        manufacture_date=today - timedelta(days=2), expiry_date=today + timedelta(days=4),
        received_date=today - timedelta(days=1), status="in_stock",
    )
    batch2 = InventoryBatch(
        batch_code="B-TEST-0002", product_id=product2.id, store_id=store2.id,
        quantity=100, unit_cost_thb=80.0,
        manufacture_date=today - timedelta(days=30), expiry_date=today + timedelta(days=240),
        received_date=today - timedelta(days=28), status="in_stock",
    )
    db.add_all([batch1, batch2])
    db.commit()
    return {
        "store1": store1, "store2": store2,
        "product1": product1, "product2": product2,
        "batch1": batch1, "batch2": batch2,
        "admin": admin, "manager": manager,
    }


def _login(client, username, password):
    resp = client.post("/api/auth/login", json={"username": username, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest.fixture()
def admin_headers(client, sample_data):
    return {"Authorization": f"Bearer {_login(client, 'admin', 'admin123')}"}


@pytest.fixture()
def manager_headers(client, sample_data):
    return {"Authorization": f"Bearer {_login(client, 'manager.bkk', 'manager123')}"}
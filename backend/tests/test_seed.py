from datetime import date

from app.models import InventoryBatch, Product, Store, User
from seed import build_batches, build_products, build_stores


def test_seed_counts_and_dates():
    seed_date = date.today()
    products = build_products(seed_date)
    stores = build_stores(seed_date)
    batches = build_batches(products, stores, seed_date)

    assert len(products) == 100
    assert len(stores) == 20
    assert len(batches) == 500

    categories = {p.category for p in products}
    assert categories == {"fresh_chicken", "fresh_pork", "seafood", "frozen_food", "processed_food"}
    assert len({p.sku for p in products}) == 100
    assert len({s.code for s in stores}) == 20
    assert len({b.batch_code for b in batches}) == 500

    provinces = {s.province for s in stores}
    assert "Bangkok" in provinces and "Chiang Mai" in provinces and "Phuket" in provinces

    for b in batches:
        assert b.expiry_date > b.manufacture_date
        assert b.received_date >= b.manufacture_date
        assert b.manufacture_date <= seed_date
        assert b.quantity >= 0
        assert b.unit_cost_thb > 0
        assert b.status in ("in_stock", "sold_out", "withdrawn")

    # Prices are realistic THB ranges per category.
    for p in products:
        assert 20 <= p.price_thb <= 500
        assert p.shelf_life_days > 0


def test_seed_is_deterministic():
    seed_date = date(2026, 12, 4)
    a = build_products(seed_date)
    b = build_products(seed_date)
    assert [p.sku for p in a] == [p.sku for p in b]
    assert [p.price_thb for p in a] == [p.price_thb for p in b]
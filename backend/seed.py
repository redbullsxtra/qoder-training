"""Seed the SmartFresh Legacy database with synthetic data.

All products, stores, prices and batches are fictional and generated for
training purposes. Nothing here represents real CPF or any other company data.

Usage:
    python seed.py            # seed only if database is empty
    python seed.py --reset    # drop all rows and reseed
"""

import argparse
import random
from datetime import date, timedelta

from app.auth import hash_password
from app.database import Base, SessionLocal, engine
from app.models import InventoryBatch, Product, Store, User

RNG = random.Random(20261204)

CATEGORY_SPECS = {
    "fresh_chicken": {
        "prefix": "CHK",
        "storage": "chilled",
        "unit": "kg",
        "shelf_life": (4, 8),
        "price": (65, 145),
        "items": [
            "Chicken Breast Skinless", "Chicken Drumsticks", "Chicken Wing Tips", "Whole Chicken",
            "Chicken Thigh Boneless", "Chicken Minced", "Chicken Liver", "Chicken Gizzard",
            "Chicken Feet", "Chicken Neck", "Chicken Tenderloin", "Chicken Wings Middle",
            "Chicken Leg Quarter", "Chicken Breast Bone-In", "Chicken Carcass", "Chicken Skin",
            "Chicken Heart", "Chicken Marinated BBQ", "Chicken Marinated Garlic", "Chicken Satay Skewers",
        ],
    },
    "fresh_pork": {
        "prefix": "PRK",
        "storage": "chilled",
        "unit": "kg",
        "shelf_life": (4, 7),
        "price": (110, 220),
        "items": [
            "Pork Belly", "Pork Loin", "Pork Shoulder", "Pork Minced", "Pork Ribs",
            "Pork Leg", "Pork Tenderloin", "Pork Neck", "Pork Hock", "Pork Liver",
            "Pork Belly Sliced", "Pork Loin Chops", "Pork Spare Ribs Cut", "Pork Jowl",
            "Pork Ear", "Pork Tongue", "Pork Marinated Honey", "Pork Marinated Pepper",
            "Pork Meatballs Raw", "Pork Sausage Raw",
        ],
    },
    "seafood": {
        "prefix": "SEA",
        "storage": "chilled",
        "unit": "kg",
        "shelf_life": (3, 6),
        "price": (140, 480),
        "items": [
            "White Shrimp 60/70", "White Shrimp 40/50", "Tiger Prawns", "Sea Bass Whole",
            "Tilapia Whole", "Mackerel Whole", "Squid Whole", "Cuttlefish", "Green Mussels",
            "Clams", "Blood Cockles", "Blue Crab", "Salmon Fillet", "Tuna Steak",
            "Threadfin Bream", "Catfish Fillet", "Oysters Shucked", "Scallops", "Squid Rings",
            "Shrimp Peeled Deveined",
        ],
    },
    "frozen_food": {
        "prefix": "FRZ",
        "storage": "frozen",
        "unit": "pack",
        "shelf_life": (180, 365),
        "price": (55, 260),
        "items": [
            "Frozen Chicken Nuggets 1kg", "Frozen French Fries 1kg", "Frozen Shrimp Wonton 500g",
            "Frozen Pork Gyoza 500g", "Frozen Chicken Karaage 1kg", "Frozen Fish Balls 500g",
            "Frozen Squid Balls 500g", "Frozen Mixed Vegetables 1kg", "Frozen Green Peas 1kg",
            "Frozen Sweet Corn 1kg", "Frozen Edamame 500g", "Frozen Spring Rolls 600g",
            "Frozen Dim Sum Set 800g", "Frozen Chicken Cordon Bleu 600g", "Frozen Fish Fillet 1kg",
            "Frozen Shrimp Tempura 500g", "Frozen Pizza Margherita 400g", "Frozen Ice Cream Vanilla 1L",
            "Frozen Ice Cream Chocolate 1L", "Frozen Mango Sticky Rice 400g",
        ],
    },
    "processed_food": {
        "prefix": "PRC",
        "storage": "ambient",
        "unit": "pack",
        "shelf_life": (90, 270),
        "price": (30, 180),
        "items": [
            "Chicken Sausage 500g", "Pork Ham Slices 400g", "Bologna 500g", "Canned Tuna in Oil 185g",
            "Canned Sardines 155g", "Instant Tom Yum Soup Cup", "Instant Green Curry Paste 400g",
            "Fish Sauce 700ml", "Oyster Sauce 600ml", "Soy Sauce 700ml", "Rice Vermicelli 500g",
            "Instant Noodles Tom Yum 5-pack", "Instant Noodles Pork 5-pack", "Canned Sweet Corn 425g",
            "Canned Pineapple 565g", "Chicken Floss 200g", "Pork Floss 200g", "Dried Shrimp 250g",
            "Salted Duck Eggs 4-pack", "Ready-to-Eat Basil Chicken 250g",
        ],
    },
}

STORES = [
    ("BKK01", "SmartFresh Bangkok Sukhumvit", "Bangkok", "Central"),
    ("BKK02", "SmartFresh Bangkok Ladprao", "Bangkok", "Central"),
    ("BKK03", "SmartFresh Bangkok Bangna", "Bangkok", "Central"),
    ("BKK04", "SmartFresh Bangkok Rama II", "Bangkok", "Central"),
    ("NBI01", "SmartFresh Nonthaburi Chaengwattana", "Nonthaburi", "Central"),
    ("SPK01", "SmartFresh Samut Prakan Mega", "Samut Prakan", "Central"),
    ("NPT01", "SmartFresh Nakhon Pathom", "Nakhon Pathom", "Central"),
    ("AYA01", "SmartFresh Ayutthaya Rojana", "Phra Nakhon Si Ayutthaya", "Central"),
    ("CNX01", "SmartFresh Chiang Mai Hang Dong", "Chiang Mai", "North"),
    ("CNX02", "SmartFresh Chiang Mai Mae Rim", "Chiang Mai", "North"),
    ("CRI01", "SmartFresh Chiang Rai", "Chiang Rai", "North"),
    ("LPG01", "SmartFresh Lampang", "Lampang", "North"),
    ("PSN01", "SmartFresh Phitsanulok", "Phitsanulok", "North"),
    ("KKN01", "SmartFresh Khon Kaen", "Khon Kaen", "Northeast"),
    ("NKR01", "SmartFresh Nakhon Ratchasima", "Nakhon Ratchasima", "Northeast"),
    ("UDN01", "SmartFresh Udon Thani", "Udon Thani", "Northeast"),
    ("UBN01", "SmartFresh Ubon Ratchathani", "Ubon Ratchathani", "Northeast"),
    ("CBI01", "SmartFresh Chonburi Amata", "Chonburi", "East"),
    ("RYG01", "SmartFresh Rayong", "Rayong", "East"),
    ("PKT01", "SmartFresh Phuket", "Phuket", "South"),
]

MANAGER_NAMES = [
    "Somchai Prasert", "Suda Wongchai", "Anan Chaiyaporn", "Malee Srisuk", "Prasit Boonmee",
    "Kanya Thongdee", "Wichai Sombat", "Nittaya Kaewmanee", "Somsak Rakdee", "Preecha Intanon",
    "Chalermchai Duangdee", "Orathai Sukhum", "Boonma Jaiyen", "Rattana Phonphan", "Sakda Meesuk",
    "Jintana Klahan", "Thawee Chokchai", "Siriporn Ngamdee", "Kriangkrai Saetang", "Wanna Chaiyo",
]

REGIONS = ["Central", "North", "Northeast", "East", "South"]


def build_products(seed_date: date) -> list[Product]:
    RNG.seed(20261204)
    products = []
    idx = 0
    for category, spec in CATEGORY_SPECS.items():
        for i, item in enumerate(spec["items"], start=1):
            idx += 1
            price = round(RNG.uniform(*spec["price"]), 2)
            products.append(
                Product(
                    sku=f"{spec['prefix']}-{i:03d}",
                    name=item,
                    category=category,
                    unit=spec["unit"],
                    price_thb=price,
                    shelf_life_days=RNG.randint(*spec["shelf_life"]),
                    storage_type=spec["storage"],
                    description=f"Synthetic {category.replace('_', ' ')} product for training data.",
                )
            )
    assert len(products) == 100
    return products


def build_stores(seed_date: date) -> list[Store]:
    RNG.seed(20261205)
    stores = []
    for i, (code, name, province, region) in enumerate(STORES):
        stores.append(
            Store(
                code=code,
                name=name,
                province=province,
                region=region,
                address=f"{RNG.randint(1, 999)} Moo {RNG.randint(1, 12)}, {province}, Thailand",
                manager_name=MANAGER_NAMES[i],
                phone=f"0{RNG.choice([2, 6, 8, 9])}{RNG.randint(10000000, 99999999)}",
                opened_date=seed_date - timedelta(days=RNG.randint(365, 3650)),
            )
        )
    assert len(stores) == 20
    return stores


def build_batches(products: list[Product], stores: list[Store], seed_date: date) -> list[InventoryBatch]:
    RNG.seed(20261206)
    batches = []
    for n in range(1, 501):
        product = RNG.choice(products)
        store = RNG.choice(stores)
        # Age spans beyond shelf life so the dataset naturally contains expired,
        # near-expiry and fresh stock without any classification logic.
        age_days = RNG.randint(0, product.shelf_life_days + 15)
        manufacture = seed_date - timedelta(days=age_days)
        expiry = manufacture + timedelta(days=product.shelf_life_days)
        received = manufacture + timedelta(days=RNG.randint(1, 3))
        quantity = RNG.randint(0, 400)
        status = "in_stock"
        if quantity == 0:
            status = "sold_out"
        elif RNG.random() < 0.05:
            status = "withdrawn"
        batches.append(
            InventoryBatch(
                batch_code=f"B-{seed_date:%Y%m%d}-{n:04d}",
                product=product,
                store=store,
                quantity=quantity,
                unit_cost_thb=round(product.price_thb * RNG.uniform(0.6, 0.8), 2),
                manufacture_date=manufacture,
                expiry_date=expiry,
                received_date=received,
                status=status,
                notes="",
            )
        )
    return batches


def seed(reset: bool = False) -> dict:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if reset:
            for model in (InventoryBatch, User, Product, Store):
                db.query(model).delete()
            db.commit()
        elif db.query(Product).count() > 0:
            print("Database already contains data; use --reset to reseed. Skipping.")
            return {"skipped": True}

        seed_date = date.today()
        products = build_products(seed_date)
        stores = build_stores(seed_date)
        db.add_all(products + stores)
        db.flush()

        batches = build_batches(products, stores, seed_date)
        db.add_all(batches)

        db.add_all(
            [
                User(
                    username="admin",
                    password_hash=hash_password("admin123"),
                    full_name="System Administrator",
                    role="admin",
                ),
                User(
                    username="manager.bkk",
                    password_hash=hash_password("manager123"),
                    full_name=MANAGER_NAMES[0],
                    role="store_manager",
                    store_id=stores[0].id,
                ),
                User(
                    username="manager.cnx",
                    password_hash=hash_password("manager123"),
                    full_name=MANAGER_NAMES[8],
                    role="store_manager",
                    store_id=stores[8].id,
                ),
            ]
        )
        db.commit()
        print(f"Seeded SmartFresh Legacy database (seed date: {seed_date.isoformat()})")
        print(f"  products: {len(products)}, stores: {len(stores)}, batches: {len(batches)}, users: 3")
        return {
            "seed_date": seed_date.isoformat(),
            "products": len(products),
            "stores": len(stores),
            "batches": len(batches),
        }
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed synthetic SmartFresh data")
    parser.add_argument("--reset", action="store_true", help="clear existing data before seeding")
    args = parser.parse_args()
    seed(reset=args.reset)
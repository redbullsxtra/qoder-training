# SmartFresh Legacy v1.0 — Data Model

Database: SQLite (`backend/smartfresh.db`), accessed through SQLAlchemy 2.x ORM.
Schema is created automatically at application startup (`Base.metadata.create_all`).

## Entity Relationship

```
users ──┐ (store_id, nullable)
        ▼
stores ──< inventory_batches >── products
```

- A **product** has many **inventory batches**.
- A **store** has many **inventory batches**.
- A **user** with role `store_manager` belongs to exactly one store.

## Tables

### users
| Column        | Type        | Notes                              |
|---------------|-------------|------------------------------------|
| id            | INTEGER PK  |                                    |
| username      | VARCHAR(50) | unique, indexed                    |
| password_hash | VARCHAR(255)| PBKDF2-HMAC-SHA256, `salt$digest`  |
| full_name     | VARCHAR(120)|                                    |
| role          | VARCHAR(20) | `admin` or `store_manager`         |
| store_id      | FK stores.id| nullable (admins have none)        |
| is_active     | BOOLEAN     |                                    |
| created_at    | DATETIME    |                                    |

### products
| Column          | Type        | Notes                                            |
|-----------------|-------------|--------------------------------------------------|
| id              | INTEGER PK  |                                                  |
| sku             | VARCHAR(30) | unique, indexed (e.g. `CHK-001`)                 |
| name            | VARCHAR(150)| indexed                                          |
| category        | VARCHAR(30) | fresh_chicken / fresh_pork / seafood / frozen_food / processed_food |
| unit            | VARCHAR(20) | `kg` or `pack`                                   |
| price_thb       | FLOAT       | retail price in THB                              |
| shelf_life_days | INTEGER     | days from manufacture to expiry                  |
| storage_type    | VARCHAR(20) | chilled / frozen / ambient                       |
| description     | TEXT        |                                                  |
| is_active       | BOOLEAN     |                                                  |
| created_at      | DATETIME    |                                                  |

### stores
| Column       | Type        | Notes                                  |
|--------------|-------------|----------------------------------------|
| id           | INTEGER PK  |                                        |
| code         | VARCHAR(20) | unique, indexed (e.g. `BKK01`)         |
| name         | VARCHAR(150)|                                        |
| province     | VARCHAR(80) | Thai province                          |
| region       | VARCHAR(30) | Central / North / Northeast / East / South |
| address      | VARCHAR(255)| synthetic                              |
| manager_name | VARCHAR(120)| synthetic                              |
| phone        | VARCHAR(30) | synthetic                              |
| opened_date  | DATE        |                                        |
| is_active    | BOOLEAN     |                                        |

### inventory_batches
| Column           | Type         | Notes                                     |
|------------------|--------------|-------------------------------------------|
| id               | INTEGER PK   |                                           |
| batch_code       | VARCHAR(40)  | unique, indexed (`B-YYYYMMDD-NNNN`)       |
| product_id       | FK products.id | indexed                                 |
| store_id         | FK stores.id | indexed                                   |
| quantity         | INTEGER      | units on hand                             |
| unit_cost_thb    | FLOAT        | cost per unit in THB                      |
| manufacture_date | DATE         | recorded manually                         |
| expiry_date      | DATE         | indexed; recorded manually                |
| received_date    | DATE         |                                           |
| status           | VARCHAR(20)  | manual: in_stock / sold_out / withdrawn   |
| notes            | TEXT         |                                           |
| created_at       | DATETIME     |                                           |
| updated_at       | DATETIME     |                                           |

**Note:** `status` is a manually maintained field. The system does **not**
derive expiry risk, alerts, or FEFO ordering from dates — those capabilities
are intentionally absent and reserved for the future modernization demo.

## Seed data (`backend/seed.py`)

Deterministic synthetic dataset, generated relative to the seed date (`date.today()`):

- **100 products** — 20 per category, realistic THB prices and shelf lives
  (fresh meat 4–8 days, seafood 3–6 days, frozen 180–365 days, processed 90–270 days).
- **20 stores** — across 5 Thai regions (Bangkok, Nonthaburi, Samut Prakan,
  Nakhon Pathom, Ayutthaya, Chiang Mai, Chiang Rai, Lampang, Phitsanulok,
  Khon Kaen, Nakhon Ratchasima, Udon Thani, Ubon Ratchathani, Chonburi, Rayong, Phuket).
- **500 inventory batches** — random product/store pairs; batch age spans
  beyond shelf life so the data naturally contains expired, near-expiry and
  fresh stock (no classification logic involved).
- **3 users** — `admin/admin123`, `manager.bkk/manager123` (BKK01),
  `manager.cnx/manager123` (CNX01).

Commands:
```bash
python seed.py          # seed only when empty
python seed.py --reset  # wipe and reseed
```
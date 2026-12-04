# SmartFresh Legacy v1.0

A working **legacy-style food retail inventory management application** for
SmartFresh Foods — a **fictional enterprise** inspired by the CP Foods (CPF)
business domain. It is the starting repository for an Agentic SDLC
modernization demonstration.

> **Disclaimer:** All products, stores, prices, batches and users are
> **synthetic training data**. Nothing in this repository represents actual
> CPF information.

## Features (v1.0 baseline)

- Basic inventory dashboard (counts, stock value, category/store breakdowns)
- Product management (CRUD, search, category filter)
- Store management (CRUD, search, region filter) — 20 stores across Thailand
- Inventory batch CRUD with pagination
- Product batch tracking with manufacturing / expiry / received dates
- Search and filtering (text, store, category, status, expiry date range)
- Basic authentication (JWT) with two roles: **administrator** and **store manager**
  (store managers may only manage inventory of their own store)

**Intentionally NOT included** (reserved for the live modernization demo):
expiry risk classification, expiry alerts, FEFO prioritization, markdown
recommendations/approvals, food waste analytics, advanced CI/CD.

## Tech stack

| Layer     | Technology                              |
|-----------|-----------------------------------------|
| Frontend  | React 18, TypeScript, Vite 5, Tailwind CSS 3 |
| Backend   | Python 3.12, FastAPI                    |
| Database  | SQLite + SQLAlchemy 2                   |
| Testing   | Pytest (52 tests)                       |
| Deployment| Docker Compose (nginx + uvicorn)        |

## Repository layout

```
backend/            FastAPI app, seed script, Dockerfile
  app/              models, schemas, auth, routers
  tests/            pytest suite
  seed.py           synthetic data generator (100 products / 20 stores / 500 batches)
frontend/           React SPA (Vite + Tailwind), Dockerfile, nginx.conf
docs/               API.md, DATA_MODEL.md, ARCHITECTURE.md
docker-compose.yml
```

## Run locally (development)

### 1. Backend

```bash
cd backend
python3.12 -m venv .venv && source .venv/bin/activate   # or: uv venv --python 3.12 .venv
pip install -r requirements.txt                          # or: uv pip install -r requirements.txt
python seed.py            # creates smartfresh.db with synthetic data
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — the Vite dev server proxies `/api` to
`http://localhost:8000`.

### Demo accounts (synthetic)

| Username      | Password    | Role          | Scope                    |
|---------------|-------------|---------------|--------------------------|
| `admin`       | `admin123`  | Administrator | Everything               |
| `manager.bkk` | `manager123`| Store manager | Bangkok Sukhumvit (BKK01)|
| `manager.cnx` | `manager123`| Store manager | Chiang Mai Hang Dong (CNX01) |

## Run with Docker Compose

```bash
docker compose up --build
```

- Frontend: http://localhost:8080 (nginx serves the SPA and proxies `/api`)
- Backend API: http://localhost:8000/docs
- The backend seeds the database automatically on first start; data persists
  in the `db-data` volume.

## Tests

```bash
cd backend
.venv/bin/python -m pytest tests -q
```

The suite covers authentication/roles, product and store CRUD + validation,
inventory CRUD + store-scope permissions + date validation + filters,
dashboard totals, and seed-data integrity (counts, categories, date logic).

## Reseed / reset data

```bash
cd backend
python seed.py --reset
```

Batch manufacture/expiry dates are generated relative to the seed date, so
reseeding always produces a realistic mix of fresh, near-expiry and expired
stock (as raw data — the app does not classify it).

## Documentation

- [docs/API.md](docs/API.md) — endpoint reference with examples
- [docs/DATA_MODEL.md](docs/DATA_MODEL.md) — schema and seed-data description
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — components and deliberate legacy limitations
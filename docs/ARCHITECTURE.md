# SmartFresh Legacy v1.0 — Architecture

SmartFresh Legacy is a deliberately simple, monolithic "legacy-style"
enterprise inventory application for a **fictional** food retail company
(inspired by the CP Foods business domain, but all data is synthetic).
It serves as the starting repository for an Agentic SDLC modernization demo.

## Components

```
┌────────────────────────┐        /api/*         ┌─────────────────────────┐
│  frontend              │ ────────────────────▶ │  backend                │
│  React 18 + TypeScript │   (Vite dev proxy     │  FastAPI (Python 3.12)  │
│  Vite 5 + Tailwind 3   │    or nginx reverse   │  SQLAlchemy 2 ORM       │
│  react-router 6        │    proxy in Docker)   │  PyJWT auth (PBKDF2)    │
└────────────────────────┘                       └───────────┬─────────────┘
                                                             │
                                                  ┌──────────▼──────────┐
                                                  │ SQLite              │
                                                  │ backend/smartfresh.db│
                                                  └─────────────────────┘
```

- **frontend/** — single-page app. Pages: Login, Dashboard, Inventory,
  Products, Stores. Plain functional enterprise UI (tables, filter bars,
  modal forms). Token stored in `localStorage`; role-aware buttons.
- **backend/** — FastAPI app factory in `app/main.py`; routers per resource
  under `app/routers/`; shared models/schemas/auth modules. No service layer,
  no migrations tool, no background jobs — intentionally "legacy".
- **docs/** — API reference, data model, this document.
- **backend/tests/** — pytest suite (52 tests) using an in-memory SQLite DB.
- **docker-compose.yml** — two services: `backend` (uvicorn, seeds on first
  start) and `frontend` (nginx serving the built SPA and proxying `/api`).

## Request flow

1. User logs in → `POST /api/auth/login` → JWT (12 h expiry).
2. SPA attaches `Authorization: Bearer …` to every call.
3. FastAPI dependency `get_current_user` decodes the JWT; `require_admin`
   gates admin-only mutations; inventory mutations additionally enforce the
   store-manager scope (`user.store_id == batch.store_id`).

## Deliberate limitations (modernization backlog)

The following are intentionally **not** implemented and will be built during
the live SDLC demonstration:

- Automated expiry risk classification
- Expiry alerts
- FEFO (first-expiry-first-out) prioritization
- Markdown recommendations and approval workflows
- Food waste analytics
- Advanced CI/CD pipelines

Other legacy traits kept on purpose: SQLite single file, no Alembic
migrations, no refresh tokens, no pagination on products/stores, Float money
columns, synchronous endpoints.
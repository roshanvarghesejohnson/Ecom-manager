# GSTFlow Automator (Python Stack)

A full replacement for the original Node.js backend, implemented with FastAPI, SQLAlchemy, Alembic, and Postgres. The existing React/Vite UI continues to work against the new API surface without changes.

## Repository Layout

```
python_gst_app/
├── backend/          # FastAPI service, Alembic migrations, Docker assets
├── frontend/         # React/Vite UI wired to /api/gst endpoints
├── infra/            # IaC & deployment helpers (WIP)
├── tests/            # Cross-cutting/system-level test plans (WIP)
├── migration_notes.md
└── README.md         # This file
```

## Prerequisites
- Python 3.11
- Node.js 20+
- Docker + Docker Compose
- PostgreSQL 15 (if running services outside Docker)

## Quick Start (local virtualenv + Vite dev server)
```bash
# Backend
cd python_gst_app/backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env   # edit DB/JWT secrets
alembic upgrade head
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd python_gst_app/frontend
npm install
VITE_API_BASE_URL=http://localhost:8000 npm run dev
```

## Quick Start (Docker Compose)
```bash
cd python_gst_app/backend
cp ../.env.example ../.env   # optional overrides
docker compose up --build
```
This launches Postgres + FastAPI on port `8000`. The React app can be served via `client/` (legacy) or `python_gst_app/frontend`.

## Packaging
Use the helper script (runs from repo root):
```bash
cd python_gst_app
./scripts/package_python_gst_app.sh         # outputs ../python_gst_app.zip
```
To set a custom filename:
```bash
./scripts/package_python_gst_app.sh gstflow_py_backend.zip
```

You can also zip manually if preferred:
```bash
cd python_gst_app
zip -r ../python_gst_app.zip .
```
Ensure tests pass (see backend README) before packaging.

## Helpful Docs
- `backend/README.md` – API surface, env vars, curl samples, tests
- `frontend/README.md` – UI setup and envs
- `migration_notes.md` – Cutover plan, dual-run strategy, rollback

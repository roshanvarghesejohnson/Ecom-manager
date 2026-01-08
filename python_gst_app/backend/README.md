# Backend (FastAPI)

Production-ready GSTFlow backend built with FastAPI, SQLAlchemy, Alembic, and Postgres.

## Environment Variables

| Key | Default | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///./dev.db` (local) | SQLAlchemy connection URL |
| `JWT_SECRET` | `changeme` | Placeholder secret for future auth |
| `ALLOWED_ORIGINS` | `*` | Comma-separated CORS origins |
| `GUNICORN_WORKERS` | `2` | Worker count in Docker entrypoint |
| `GUNICORN_TIMEOUT` | `90` | Request timeout (seconds) |

See `python_gst_app/env.example` for a full list including Postgres + frontend vars.

## Local Development
```bash
cd python_gst_app/backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../env.example ../.env        # optional overrides
alembic upgrade head             # create tables
uvicorn app.main:app --reload --port 8000
```

## Database Tasks
```bash
# auto-generate new migration stub
alembic revision --autogenerate -m "describe change"

# apply migrations
alembic upgrade head
```

## Tests
```bash
source .venv/bin/activate
PYTHONPATH=app pytest app/tests/unit app/tests/integration
```

## Docker / Compose
```bash
cd python_gst_app/backend
docker compose up --build
```
This brings up Postgres + backend. The service runs Alembic migrations automatically before starting Gunicorn.

## Key Endpoints
- `GET /api/health` – readiness probe
- `POST /api/gst/amazon` – multipart upload (`file` or `amazon`, optional `period`, `etin`)
- `POST /api/gst/generate` – multipart or JSON payload (supports `platform` selector)
- `GET /api/gst/export/json/{file_id}` – return stored GSTR-1 payload
- `GET /api/gst/export/xlsx/{file_id}` – Excel workbook (raw + normalized + GSTR)

### Sample cURL
```bash
curl -X POST http://localhost:8000/api/gst/amazon \
  -F "file=@sample_data/amazon_min.csv" \
  -F "period=062024"

curl http://localhost:8000/api/gst/export/json/<file_id>
```

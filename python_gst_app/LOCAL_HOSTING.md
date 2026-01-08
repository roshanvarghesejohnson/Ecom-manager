# Local Hosting Guide

This guide will help you set up and run the Python GST App locally on your machine.

## Prerequisites

- Docker and Docker Compose installed
- Node.js and npm installed (for frontend)
- Python 3.11+ (optional, for local development without Docker)

## Quick Start

### Option 1: Automated Setup (Recommended)

Run the startup script:

```bash
cd python_gst_app
./start_local.sh
```

This will:
- Create `.env` file from `env.example` if it doesn't exist
- Start the backend and database using Docker Compose
- Display service URLs and next steps

### Option 2: Manual Setup

#### Step 1: Create Environment File

```bash
cd python_gst_app
cp env.example .env
```

Edit `.env` if you need to change any default values (database credentials, ports, etc.).

#### Step 2: Start Backend and Database

```bash
cd backend
docker compose up --build
```

This will:
- Build the backend Docker image
- Start PostgreSQL database
- Run database migrations automatically
- Start the FastAPI backend on port 8000

#### Step 3: Start Frontend (in a new terminal)

```bash
cd client
npm install  # Only needed first time
npm run dev
```

The frontend will be available at `http://localhost:5173`

## Service URLs

Once everything is running:

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Health Check**: http://localhost:8000/api/health
- **Database**: localhost:5433 (PostgreSQL)

## Verifying the Setup

1. **Check backend health**:
   ```bash
   curl http://localhost:8000/api/health
   ```
   Should return: `{"status":"ok"}`

2. **Check Docker containers**:
   ```bash
   cd python_gst_app/backend
   docker compose ps
   ```
   Both `gstflow_db` and `gstflow_backend` should be running.

3. **View logs**:
   ```bash
   cd python_gst_app/backend
   docker compose logs -f
   ```

## Stopping the Services

```bash
cd python_gst_app/backend
docker compose down
```

To also remove volumes (database data):
```bash
docker compose down -v
```

## Troubleshooting

### Port Already in Use

If port 8000 or 5433 is already in use, edit `.env` and change:
- `API_PORT=8000` to a different port
- `POSTGRES_PORT=5433` to a different port

### Database Connection Issues

1. Ensure Docker is running
2. Check that the database container is healthy:
   ```bash
   docker compose ps
   ```
3. Verify database credentials in `.env` match `docker-compose.yml`

### Frontend Can't Connect to Backend

1. Ensure backend is running on port 8000
2. Check `VITE_API_BASE_URL` in `.env` (should be `http://localhost:8000`)
3. Verify the proxy configuration in `client/vite.config.ts`

## Development Mode

For local development without Docker:

### Backend (Local Python)

```bash
cd python_gst_app/backend
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Update .env to use SQLite for local dev:
# DATABASE_URL=sqlite:///./dev.db

alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### Frontend (Local)

```bash
cd client
npm install
npm run dev
```

## Environment Variables

Key environment variables in `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+psycopg://gstflow:gstflow@db:5432/gstflow` | Database connection string |
| `JWT_SECRET` | `change-this-jwt-secret` | Secret for JWT tokens (change in production!) |
| `ALLOWED_ORIGINS` | `http://localhost:5173,http://localhost:4173` | CORS allowed origins |
| `API_PORT` | `8000` | Backend API port |
| `POSTGRES_PORT` | `5433` | PostgreSQL port (host) |
| `VITE_API_BASE_URL` | `http://localhost:8000` | Frontend API base URL |

## Next Steps

1. Access the frontend at http://localhost:5173
2. Upload GST data files through the UI
3. Generate GSTR-1 reports
4. Download JSON or Excel exports

For API documentation, visit http://localhost:8000/docs (FastAPI auto-generated docs).


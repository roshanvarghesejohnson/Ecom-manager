# Backend - Amazon Profitability Tracker

FastAPI backend for processing and analyzing e-commerce profitability data.

## Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run server
python run.py
```

## API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Database

The application uses SQLite by default. The database is automatically created on first run.

To reset the database:
```bash
rm app.db
python run.py  # Will recreate tables
```

## Development

To run with auto-reload:
```bash
uvicorn app.main:app --reload --port 8000
```

## Environment Variables

Create a `.env` file:
```
DATABASE_URL=sqlite:///./app.db
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=52428800
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```








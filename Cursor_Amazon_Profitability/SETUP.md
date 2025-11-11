# Setup Guide - Amazon Profitability Tracker

Complete setup guide for development and production deployment.

## Development Setup

### Prerequisites
- Python 3.8 or higher
- Node.js 18 or higher (v20+ recommended)
- npm or yarn
- Git (optional)

### Step-by-Step Setup

#### 1. Backend Setup

```bash
# Navigate to backend directory
cd Cursor_Amazon_Profitability/backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Upgrade pip
pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt

# Create uploads directory
mkdir -p uploads
touch uploads/.gitkeep

# Verify installation
python -c "import fastapi; import sqlalchemy; import pandas; print('All dependencies installed successfully!')"
```

#### 2. Frontend Setup

```bash
# Navigate to frontend directory (open new terminal)
cd Cursor_Amazon_Profitability/frontend

# Install dependencies
npm install

# Verify installation
npm list react react-router-dom axios
```

#### 3. Environment Configuration (Optional)

**Backend** - Create `backend/.env`:
```env
DATABASE_URL=sqlite:///./app.db
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=52428800
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

**Frontend** - Create `frontend/.env`:
```env
VITE_API_URL=http://localhost:8000/api
```

#### 4. First Run

**Terminal 1 - Backend**:
```bash
cd backend
source venv/bin/activate  # if not already activated
python run.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Terminal 2 - Frontend**:
```bash
cd frontend
npm run dev
```

You should see:
```
  VITE ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

#### 5. Verify Installation

1. Open browser to `http://localhost:5173`
2. You should see the Amazon Profitability Tracker dashboard
3. Check backend API docs at `http://localhost:8000/docs`

## Production Deployment

### Docker Deployment (Recommended)

Create `docker-compose.yml` in project root:

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///./app.db
    volumes:
      - ./backend/uploads:/app/uploads
      - ./backend/app.db:/app/app.db

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend
```

Deploy:
```bash
docker-compose up -d
```

### Manual Deployment

#### Backend (Ubuntu/Debian)

```bash
# Install system dependencies
sudo apt update
sudo apt install python3 python3-pip python3-venv nginx

# Setup application
cd /var/www/profitability-tracker/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn

# Run with Gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

#### Frontend

```bash
# Build frontend
cd frontend
npm install
npm run build

# Serve with nginx
sudo cp -r dist/* /var/www/html/
```

Configure nginx:
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        root /var/www/html;
        try_files $uri /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Troubleshooting

### Backend Issues

**Import Errors**:
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

**Database Issues**:
```bash
# Reset database
rm app.db
python run.py  # Will recreate
```

**Port Already in Use**:
```bash
# Find and kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

### Frontend Issues

**Build Errors**:
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

**Vite Cache Issues**:
```bash
rm -rf node_modules/.vite
npm run dev
```

**API Connection Errors**:
- Check that backend is running on port 8000
- Verify VITE_API_URL in .env
- Check browser console for CORS errors

## Database Migration (SQLite to PostgreSQL)

1. Install PostgreSQL and psycopg2:
```bash
pip install psycopg2-binary
```

2. Update `backend/.env`:
```env
DATABASE_URL=postgresql://user:password@localhost/profitability_db
```

3. Create database:
```bash
createdb profitability_db
```

4. Run application - tables will be created automatically

## Performance Optimization

### Backend
- Use PostgreSQL instead of SQLite for production
- Add Redis for caching
- Configure Gunicorn workers based on CPU cores

### Frontend
- Enable gzip compression in nginx
- Use CDN for static assets
- Implement lazy loading for routes

## Security Checklist

- [ ] Change default secret keys
- [ ] Enable HTTPS/SSL
- [ ] Set up authentication (future feature)
- [ ] Configure CORS properly for production
- [ ] Regular dependency updates
- [ ] Backup database regularly
- [ ] Sanitize file uploads
- [ ] Rate limiting on API endpoints

## Monitoring

### Backend Logs
```bash
# Real-time logs
tail -f backend/app.log

# With Gunicorn
gunicorn --access-logfile - --error-logfile - app.main:app
```

### Database Size
```bash
# SQLite
ls -lh backend/*.db

# PostgreSQL
psql -c "SELECT pg_size_pretty(pg_database_size('profitability_db'));"
```

## Backup and Restore

### Backup
```bash
# Backup database
cp backend/app.db backend/app.db.backup

# Backup uploads
tar -czf uploads_backup.tar.gz backend/uploads/
```

### Restore
```bash
# Restore database
cp backend/app.db.backup backend/app.db

# Restore uploads
tar -xzf uploads_backup.tar.gz -C backend/
```

## Support

For issues, check:
1. Main README.md
2. Backend README.md
3. Frontend README.md
4. API documentation at `/docs`








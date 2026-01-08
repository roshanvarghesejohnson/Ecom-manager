# Quick Start - Local Hosting

## ✅ Current Status

Your application is now running locally!

- **Backend API**: http://localhost:8000 ✅
- **Database**: PostgreSQL on port 5433 ✅
- **Health Check**: http://localhost:8000/api/health ✅

## 🚀 Start Frontend

Open a new terminal and run:

```bash
cd client
npm install  # Only needed first time
npm run dev
```

Then access the frontend at: **http://localhost:5173**

## 📋 Useful Commands

### View Backend Logs
```bash
cd python_gst_app/backend
docker compose logs -f
```

### Stop Services
```bash
cd python_gst_app/backend
docker compose down
```

### Restart Services
```bash
cd python_gst_app/backend
docker compose restart
```

### Check Service Status
```bash
cd python_gst_app/backend
docker compose ps
```

### Test Backend API
```bash
curl http://localhost:8000/api/health
```

## 🔧 Configuration

Environment variables are in: `python_gst_app/.env`

Key settings:
- `API_PORT=8000` - Backend port
- `POSTGRES_PORT=5433` - Database port (host)
- `VITE_API_BASE_URL=http://localhost:8000` - Frontend API URL

## 📚 Full Documentation

See `LOCAL_HOSTING.md` for detailed setup instructions and troubleshooting.

## 🎯 Next Steps

1. Start the frontend (see above)
2. Access http://localhost:5173
3. Upload GST data files
4. Generate GSTR-1 reports


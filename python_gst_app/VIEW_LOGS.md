# View Application Logs

## Backend Logs (Docker Compose)

### View all backend logs (follow mode)
```bash
cd python_gst_app/backend
docker compose logs -f backend
```

### View last 50 lines of backend logs
```bash
cd python_gst_app/backend
docker compose logs --tail=50 backend
```

### View all services logs (backend + database)
```bash
cd python_gst_app/backend
docker compose logs -f
```

### View database logs
```bash
cd python_gst_app/backend
docker compose logs -f db
```

### View logs since a specific time
```bash
cd python_gst_app/backend
docker compose logs --since 10m backend  # Last 10 minutes
docker compose logs --since 1h backend   # Last 1 hour
```

## Frontend Logs

The frontend logs are displayed in the terminal where you ran `npm run dev`. If you need to see them:

1. Check the terminal where frontend is running
2. Or restart the frontend to see logs:
   ```bash
   cd client
   npm run dev
   ```

## Quick Commands Reference

```bash
# Backend logs (follow)
cd python_gst_app/backend && docker compose logs -f backend

# Backend logs (last 100 lines)
cd python_gst_app/backend && docker compose logs --tail=100 backend

# All services logs
cd python_gst_app/backend && docker compose logs -f

# Backend logs with timestamps
cd python_gst_app/backend && docker compose logs -f --timestamps backend
```


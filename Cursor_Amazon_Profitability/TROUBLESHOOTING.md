# Troubleshooting Guide

Common issues and their solutions for the Amazon Profitability Tracker.

## Node.js Version Issues

### Symptom
```
You are using Node.js 18.x. Vite requires Node.js version 20.19+ or 22.12+
TypeError: crypto.hash is not a function
```

### Solution Option 1: Use Compatible Package Versions (Implemented)
The project has been configured to work with Node.js 18+:
- Vite 5.4.2 (instead of 7.x)
- @vitejs/plugin-react 4.3.1 (instead of 5.x)
- react-router-dom 6.26.1 (instead of 7.x)

These versions work perfectly with Node.js 18 and provide all the features you need.

### Solution Option 2: Upgrade Node.js
If you prefer to use the latest packages, upgrade Node.js to version 20+:

**Using nvm (Recommended)**:
```bash
# Install nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
source ~/.bashrc

# Install and use Node 20
nvm install 20
nvm use 20
nvm alias default 20

# Then reinstall packages
cd frontend
rm -rf node_modules package-lock.json
npm install
```

**Using NodeSource Repository (Ubuntu/Debian)**:
```bash
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# Verify
node --version  # Should show v20.x.x
```

## Frontend Won't Start

### Port Already in Use
```bash
# Kill process on port 5173
lsof -ti:5173 | xargs kill -9

# Or find and kill manually
lsof -i :5173
kill -9 <PID>
```

### Module Not Found Errors
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Vite Cache Issues
```bash
cd frontend
rm -rf node_modules/.vite
npm run dev
```

## Backend Won't Start

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or find and kill manually
lsof -i :8000
kill -9 <PID>
```

### Import Errors
```bash
cd backend
source venv/bin/activate
pip install --force-reinstall -r requirements.txt
```

### Virtual Environment Issues
```bash
cd backend
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Database Issues

### Reset Database
```bash
cd backend
rm -f app.db
python run.py  # Will recreate tables automatically
```

### Database Locked
```bash
# Stop all backend processes
pkill -f "python.*run.py"
pkill -f "uvicorn"

# Remove database
rm -f backend/app.db

# Restart
cd backend
source venv/bin/activate
python run.py
```

## Upload Issues

### File Upload Fails
- **Check file format**: Must be CSV, XLSX, or XLS
- **Check file size**: Default max is 50MB
- **Check uploads directory**: `mkdir -p backend/uploads`
- **Check permissions**: `chmod 755 backend/uploads`

### Report Processing Fails
- Check backend logs for detailed error
- Verify column names match expected format
- Update column mapping in `backend/app/services/report_processor.py`

## CORS Errors

### Symptom
```
Access to XMLHttpRequest blocked by CORS policy
```

### Solution
Update `backend/.env`:
```env
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

Or in `backend/app/config.py`, add your frontend URL to `cors_origins`.

## API Connection Issues

### Frontend Can't Reach Backend

**Check backend is running**:
```bash
curl http://localhost:8000
# Should return: {"status":"healthy"...}
```

**Verify API URL in frontend**:
Create/update `frontend/.env`:
```env
VITE_API_URL=http://localhost:8000/api
```

**Check browser console** for detailed errors (F12 → Console tab)

## Performance Issues

### Slow Report Processing
- Large files take time to process
- Check `backend.log` for progress
- Consider upgrading to PostgreSQL for better performance
- Add indexing to frequently queried columns

### Slow Frontend
- Clear browser cache
- Check for console errors
- Disable browser extensions
- Try incognito mode

## Common Error Messages

### "Cannot find module 'X'"
```bash
# Frontend
cd frontend
npm install X

# Backend
cd backend
source venv/bin/activate
pip install X
```

### "Permission denied"
```bash
# Fix file permissions
chmod +x start.sh
chmod 755 backend/uploads
```

### "No such file or directory: uploads"
```bash
mkdir -p backend/uploads
touch backend/uploads/.gitkeep
```

## Development Issues

### Hot Reload Not Working

**Frontend**:
- Vite hot reload should work automatically
- If not, check file permissions
- Try `npm run dev -- --force`

**Backend**:
- Uvicorn auto-reload is enabled in development
- If changes aren't reflected, restart manually

### Changes Not Showing

**Frontend**:
```bash
# Hard refresh browser
Ctrl+Shift+R  # Linux/Windows
Cmd+Shift+R   # Mac

# Or clear cache
rm -rf frontend/node_modules/.vite
```

**Backend**:
```bash
# Restart server
# Find process
lsof -ti:8000 | xargs kill
# Restart
cd backend && source venv/bin/activate && python run.py
```

## Checking Logs

### Backend Logs
```bash
# If using start.sh
tail -f backend.log

# If running directly
cd backend
python run.py  # Logs appear in terminal
```

### Frontend Logs
```bash
# If using start.sh
tail -f frontend.log

# If running directly
cd frontend
npm run dev  # Logs appear in terminal
```

### Browser Console
- Press F12
- Go to Console tab
- Look for red errors

## Network Issues

### Can't Access from Other Devices

**Backend** - Update `run.py`:
```python
uvicorn.run(
    "app.main:app",
    host="0.0.0.0",  # Listen on all interfaces
    port=8000,
    reload=True
)
```

**Frontend** - Run with:
```bash
npm run dev -- --host
```

**Firewall**:
```bash
# Allow ports through firewall
sudo ufw allow 8000
sudo ufw allow 5173
```

## Still Having Issues?

1. **Check the logs** first (backend.log, frontend.log, browser console)
2. **Search for the error message** in documentation
3. **Try the nuclear option**:
   ```bash
   # Complete reset
   cd Cursor_Amazon_Profitability
   
   # Backend
   cd backend
   rm -rf venv app.db
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   
   # Frontend
   cd ../frontend
   rm -rf node_modules package-lock.json node_modules/.vite
   npm install
   ```

4. **Verify system requirements**:
   - Python 3.8+: `python3 --version`
   - Node.js 18+: `node --version`
   - npm 8+: `npm --version`

## Getting Help

When reporting issues, include:
- Operating system and version
- Node.js version (`node --version`)
- Python version (`python3 --version`)
- Exact error message
- Steps to reproduce
- Relevant log output








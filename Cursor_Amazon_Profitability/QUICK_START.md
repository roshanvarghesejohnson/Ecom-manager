# Quick Start Guide

Get up and running in 5 minutes!

## Option 1: Automated Setup (Recommended)

```bash
cd Cursor_Amazon_Profitability
./start.sh
```

This will:
1. Set up the backend (Python virtual environment + dependencies)
2. Set up the frontend (Node modules)
3. Start both servers
4. Open the application automatically

## Option 2: Manual Setup

### Terminal 1 - Backend
```bash
cd Cursor_Amazon_Profitability/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run.py
```

### Terminal 2 - Frontend
```bash
cd Cursor_Amazon_Profitability/frontend
npm install
npm run dev
```

## Access the Application

🌐 **Frontend**: http://localhost:5173  
🔌 **Backend API**: http://localhost:8000  
📚 **API Docs**: http://localhost:8000/docs

## First Steps

1. **Upload a Report**
   - Click "Upload Report" in the sidebar
   - Select your Amazon settlement report (CSV or Excel)
   - Click "Upload and Process"

2. **View Dashboard**
   - Navigate to "Dashboard" to see your profitability overview
   - View top performers and loss-makers

3. **Analyze Orders**
   - Click "Orders" to see detailed order breakdown
   - Filter by SKU to focus on specific products

4. **Check Products**
   - Visit "Products (SKUs)" to see profitability by product
   - Identify which items need attention

## Stopping the Servers

### If using start.sh:
- Press `Ctrl+C` in the terminal
- Or use the PIDs shown when started: `kill <PID1> <PID2>`

### If running manually:
- Press `Ctrl+C` in each terminal window

## Need Help?

- **Full Documentation**: See [README.md](./README.md)
- **Setup Issues**: See [SETUP.md](./SETUP.md)
- **API Reference**: Visit http://localhost:8000/docs when running

## Common Issues

**Port Already in Use?**
```bash
# Kill process on port 8000 (backend)
lsof -ti:8000 | xargs kill -9

# Kill process on port 5173 (frontend)
lsof -ti:5173 | xargs kill -9
```

**Backend Won't Start?**
```bash
cd backend
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

**Frontend Won't Start?**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

---

**Ready to track your profitability?** 🚀📊








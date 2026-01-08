# Project Playground

This workspace contains multiple projects organized in separate directories.

## Projects

### 0. GSTFlow Automator (Python Rewrite)
**GST Filing Automation – FastAPI Edition**

`python_gst_app/` contains the production-grade FastAPI backend, shared React frontend, infra assets, and migration docs required to replace the legacy Node.js stack.

**Tech Stack**: FastAPI, SQLAlchemy, Alembic, Postgres, React (Vite), Docker, GitHub Actions  
**Status**: In Progress (targeted for production cutover)  
📦 Deliverable: `python_gst_app.zip` (see project README for packaging steps)

**Quick Start (Docker Compose)**:
```bash
cd python_gst_app/backend
cp ../.env.example ../.env        # adjust values
docker compose up --build
```

**Quick Start (Local dev)**:
```bash
cd python_gst_app/backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload

# new terminal
cd ../../client
npm run dev
```

---

### 1. GSTFlow Automator
**GST Filing Automation for E-commerce Sellers**

A full-stack TypeScript application that transforms Amazon, Flipkart, and Meesho settlement exports into GST-ready JSON (GSTR-1) payloads and analytics workbooks.

**Tech Stack**: Node.js (Express + TypeScript), React (Vite + TypeScript), XLSX, jsonschema  
**Status**: MVP Complete  
📖 [View Documentation](./docs/GSTFLOW_README.md)

**Quick Start (legacy stack)**:
```bash
# Install dependencies
cd server && npm install
cd ../client && npm install

# Run backend (from /server)
npm run dev

# Run frontend (from /client)
npm run dev
```

---

### 2. Cursor_Amazon_Profitability
**E-commerce Profitability Tracker**

A comprehensive web application that helps Amazon and e-commerce sellers track their profitability. Upload reports, analyze individual orders, and identify profitable vs loss-making products.

**Tech Stack**: Python (FastAPI), React, SQLite  
**Status**: Active Development  
📖 [View Full Documentation](./Cursor_Amazon_Profitability/README.md)

**Quick Start**:
```bash
# Backend
cd Cursor_Amazon_Profitability/backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python run.py

# Frontend (new terminal)
cd Cursor_Amazon_Profitability/frontend
npm install
npm run dev
```

---

### 3. Pomodoro_Timer
**Desktop Pomodoro Timer Application**

A beautiful desktop timer application for managing work sessions and breaks using the Pomodoro Technique.

**Tech Stack**: Python (Tkinter)  
**Status**: Completed  
📖 [View Full Documentation](./Pomodoro_Timer/README.md)

**Quick Start**:
```bash
cd Pomodoro_Timer
./setup.sh
./launch.sh
```

---

## Workspace Structure

```
Project Playground/
├── docs/                            # Aggregated documentation
├── server/                          # GSTFlow Automator backend
├── client/                          # GSTFlow Automator frontend
├── Cursor_Amazon_Profitability/     # E-commerce profitability tracker
│   ├── backend/                     # FastAPI backend
│   └── frontend/                    # React frontend
└── Pomodoro_Timer/                  # Desktop timer app
```

## Getting Help

Each project has its own README with detailed setup instructions, usage guides, and troubleshooting tips.

- **Amazon Profitability Tracker**: See `./Cursor_Amazon_Profitability/README.md`
- **Pomodoro Timer**: See `./Pomodoro_Timer/README.md`






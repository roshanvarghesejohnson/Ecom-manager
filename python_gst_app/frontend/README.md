# Frontend (React + Vite)

This folder houses the dark-mode React UI previously located in `client/`. It now targets the FastAPI backend exposed at `http://localhost:8000`.

## Setup
```bash
cd python_gst_app/frontend
npm install
```

## Development Server
```bash
VITE_API_BASE_URL=http://localhost:8000 npm run dev
```
Configure `VITE_API_BASE_URL` (or create `.env.local`) to point at the backend hostname when running in other environments.

## Production Build
```bash
npm run build
npm run preview
```

## Notes
- Multi-file uploads are queued but processed sequentially per backend expectations.
- Download buttons call `/api/gst/export/json|xlsx/{fileId}` on the Python service.
- Styling and components remain compatible with the legacy Node backend, enabling A/B testing during migration.

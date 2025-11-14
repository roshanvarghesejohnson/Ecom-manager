# GSTFlow Automator

GSTFlow Automator converts marketplace settlement exports into GST-ready JSON (GSTR-1 style) and Excel workbooks. The system consists of a TypeScript/Express backend and a Vite/React frontend with a dark UI tailored for finance workflows.

## Features

- **Upload orchestration**: Upload multiple CSV/XLS/XLSX files per marketplace (Amazon, Flipkart, Meesho) in a single request.
- **Dynamic normalization**: Platform-specific column mappings convert exports into canonical transaction rows with deterministic rounding.
- **GST payload builder**: Generates full GST payload with `gstin`, `fp`, `b2cs`, `supeco`, and `doc_issue` sections, plus SHA-256 hash.
- **Excel export**: Download Excel workbook containing `RawInputs`, `NormalizedTransactions`, `Aggregates`, `Anomalies`, and `FinalITRPreview` sheets.
- **Schema validation**: Validates payloads against a bundled JSON schema using `jsonschema`.
- **Dark-themed UI**: Greeting header, tabbed navigation (Upload, Dashboard, Settings, About), normalized preview grid, collapsible JSON viewer, download controls.
- **Config isolation**: Supplier GSTINs and POS codes live on the server only and are not exposed to the client.
- **Isolated platform processors**: Dedicated modules for Amazon, Flipkart, and Meesho encapsulate parsing + mapping logic so changes remain platform-scoped.
- **Cross-platform aggregation**: Upload files from multiple marketplaces in one request—the system merges them into a single GSTR-1 payload with deterministic grouping.

## Architecture Overview

```
client/ (React + Vite)
  src/
    App.tsx                # Tabs, upload workflow, preview, downloads
    App.css / index.css    # Dark theme styling

server/ (Express + TypeScript)
  src/
    index.ts               # App bootstrap, static hosting, middleware
    routes/gst.ts          # /api/gst/process & export endpoints
    services/
      processors/          # Platform-specific processors + shared base helpers
      dataAggregator.ts    # Merges platform responses into a single normalization
      gstProcessor.ts      # End-to-end orchestration for GST generation
      gstMapper.ts         # GST payload builder + hashing
      exportService.ts     # Excel generation via xlsx
      resultStore.ts       # In-memory storage for generated payloads
    utils/validation.ts    # JSON schema validation
    config/                # POS codes & supplier GSTIN mappings
    column_mappings/       # Marketplace column mapping files
  tests/                   # Jest unit + integration tests
schema/gst_schema.json     # Bundled schema (download script available)
scripts/                   # Build helpers
```

## Backend Endpoints

| Endpoint | Method | Description |
| --- | --- | --- |
| `/health` | GET | Readiness probe |
| `/api/gst/process` | POST | Multipart upload handler. Accepts `files` plus a `platform` string/JSON array (one entry per file). Returns GST JSON, aggregates, preview rows, anomalies, and `fileId`. |
| `/api/gst/export/json?fileId=` | GET | Download GST JSON for a processed upload |
| `/api/gst/export/xlsx?fileId=` | GET | Download Excel workbook for a processed upload |

## Setup & Development

### Prerequisites

- Node.js 20+
- npm 9+

### Install Dependencies

```bash
# Backend
cd server
npm install

# Frontend
cd ../client
npm install
```

### Run in Development Mode

```bash
# Terminal 1 - backend
cd server
npm run dev

# Terminal 2 - frontend
cd client
npm run dev
```

Frontend dev server proxies `/api` calls to `http://localhost:4000`. Set `VITE_API_BASE_URL` in `.env` if using a different target.

### Environment Variables

Copy `.env.example` to `.env` at the workspace root or within `server/` as needed.

| Variable | Default | Description |
| --- | --- | --- |
| `PORT` | `4000` | Backend port |
| `LOG_LEVEL` | `info` | Pino log level |
| `VITE_API_BASE_URL` | `http://localhost:4000` | Frontend API target |

### Tests

```bash
cd server
npm run test           # Unit + integration tests via Jest
npm run test -- --watch
npm run typecheck
```

Test coverage focuses on core GST aggregation logic (`parserService`) and payload synthesis (`gstMapper`), along with an integration test for the upload endpoint.

### Linting & Formatting

```bash
# Backend
cd server
npm run lint

# Frontend
cd client
npm run lint
```

### Docker

Build and run the combined application via Docker:

```bash
docker compose up --build
```

The service will be available on `http://localhost:4000` (API) and serves the compiled frontend from the same origin.

### CI

The project includes `.github/workflows/ci.yml` to install dependencies, run linting, tests, type checks, build artifacts, and build the Docker image.

## Utilities

- `scripts/download_schema.py` — Attempts to download the latest GST schema; falls back to bundled schema.
- `scripts/generate_sample_fixture.py` — Creates a synthetic Amazon CSV for local testing.

## Developer Notes

- Supplier GSTINs are stored server-side (`server/src/config/supplierGstins.json`) and are never exposed on the frontend.
- Column mappings are modular; add new marketplace support by dropping a JSON mapping file under `server/src/column_mappings`.
- Rounding is deterministic to two decimals across aggregation outputs.
- Payloads are cached in-memory for retrieval; consider external storage for production-scale workloads.




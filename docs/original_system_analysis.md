# Original System Analysis – Project Playground

This document captures how the existing **Project Playground** (Node.js/TypeScript) GST automation system currently behaves. It will serve as the reference specification for the Python rewrite.

---

## 1. High-Level Architecture
- **Frontend**: React + Vite single-page app (`client/`). Dark-themed UI with tabs. Upload tab lets users pick platform (Amazon, Flipkart, Meesho), upload one or more CSV/XLSX files, and request GST JSON generation.
- **Backend**: Express + TypeScript (`server/`). Provides REST endpoints to ingest files, normalize data, aggregate totals, and emit GST-compliant JSON + Excel exports. Implements multi-platform support, per-platform processors, schema validation, and temporary in-memory storage for export downloads.
- **Data Flow**:
  1. User selects platform(s) in the UI, uploads files.
  2. Frontend POSTs to `/api/gst/process` (multipart). Optionally includes JSON describing platform assignments per file.
  3. Backend groups files by platform, runs each through a processor (`amazonProcessor`, `flipkartProcessor`, `meeshoProcessor`) using shared `baseProcessor` for parsing & normalization.
  4. Combined rows feed into `calculateAggregates` to build b2cs/supeco/docIssue aggregates.
  5. `gstMapper` produces a fully validated GST payload and stores it by `fileId`.
  6. Response includes GST JSON plus preview rows and metadata. Client can subsequently download Excel/JSON via export endpoints.

---

## 2. Backend Endpoints (current behavior)

| Method | Path | Purpose | Key Inputs | Response |
| --- | --- | --- | --- | --- |
| `POST` | `/api/gst/process` | Primary multi-platform upload endpoint. | Multipart form with `files[]`. Body may include `platform`, `platforms`, `platformMap`, or `platformAssignments` to map files → platform; value can be string, array, or JSON object keyed by filename. | `200 OK` with `{ message, fileId, output (GST JSON), sellerGstin, aggregates, anomalies, previewRows (max 50), platforms }`. Errors include 400 for missing files/platform metadata, 404 for lookup failures. |
| `GET` | `/api/gst/export/json?fileId=` | Retrieve previously generated GST JSON by ID. | `fileId` query param. | GST JSON body or 404 if not found. |
| `GET` | `/api/gst/export/xlsx?fileId=` | Download Excel workbook with multiple sheets (RawInputs, NormalizedTransactions, Aggregates, Anomalies, FinalITRPreview). | `fileId` query param. | XLSX binary stream or 404. |
| `GET` | `/health` (exposed in `src/index.ts`) | Health check used by monitoring. | None. | `{ status: "ok" }`. |

*Note*: There is no dedicated `/api/gst/amazon` route in the current Node backend; multi-platform uploads are handled by a single `/api/gst/process` endpoint. Export endpoints rely on in-memory result store (`resultStore.ts`).

---

## 3. Parsing & Normalization

### Files & Formats
- Accepts CSV (.csv) and Excel (.xls/.xlsx). Files parsed via `@fast-csv/parse` or `xlsx` packages.
- File size limited to 20 MB per upload via Multer configuration.

### Header Mapping
- Uses per-platform JSON column mapping files (`src/column_mappings/{amazon,flipkart,meesho}.json`).
- `baseProcessor.mapRow` normalizes header names (lowercase, strip spaces/punct) and maps to canonical fields such as `invoice_no`, `invoice_date`, `tax_exclusive_gross`, etc.

### Normalized Row Shape (`UploadedRow`)
Key fields include:
- `invoice_no`, `invoice_date`, `transaction_type`, `order_id`
- `quantity`, `item_description`, `hsn`, `sku`
- `tax_exclusive_gross`, `cgst_tax`, `sgst_tax`, `igst_tax`, `utgst_tax`, `compensatory_cess`, `total_tax_amount`
- `ship_to_state`, `bill_from_state`, `shipping_amount`, `promo_discounts`
- `credit_note_no`, `credit_note_date`, `seller_gstin`
- Computed values: `taxable_value`, `gst_type` (`INTRA`/`INTER`), `invoice_value`, `platform`

### Computed Tax Logic (in `computeTaxableValues`)
- Normalizes numeric fields, fills missing tax columns with 0.
- `total_tax_amount` = provided or sum of tax components.
- `taxable_value` = tax exclusive gross − discounts + shipping.
- `invoice_value` = taxable value + total tax.
- `gst_type` determined by comparing POS codes derived from ship/bill states.

### Anomalies
- Parser collects anomalies for rows that fail normalization.
- Example: missing seller GSTIN results in anomaly message appended to response.

---

## 4. Aggregation Logic (`calculateAggregates`)

### b2cs Grouping
- Group key: `(pos, rt)` after determining `sply_ty`.
- `pos`: state code via `pos_codes.json` (standard GST state list).
- `rt`: derived from tax amounts (tax / taxable value * 100). Guard for divide-by-zero cases.
- Aggregated values: `txval`, `iamt`, `camt`, `samt`, `csamt`. All rounded to 2 decimals.
- Distinguishes `INTRA` vs `INTER` based on seller vs ship-to state code.

### supeco (Supplier Eco system)
- Grouped by supplier GSTIN (seller_gstin). Totals:
  - `suppval`: invoice value sum (taxable + tax).
  - `taxval`: taxable sum.
  - `igst`, `cgst`, `sgst`, `cess`: sums by component.

### doc_issue (Document Issue Summary)
- `doc_typ` derived from transaction type (Invoice vs Credit/Debit).
- Tracks `from`, `to`, `totnum`, `cancel`, `net_issue` for each doc type.
- For credit notes, uses `credit_note_no` if available.

---

## 5. GST Payload Assembly (`gstMapper.ts`)
- `buildGstPayload` merges platform results, determines final GSTIN, version, `fp` (filing period), hash.
- Produces structure: `{ gstin, fp, version, hash, b2cs, supeco: { clttx }, doc_issue: { doc_det } }`.
- Uses `supplierGstins.json` to substitute supplier GSTINs per platform.
- Hash = SHA-256 of payload without `hash` field.
- Validated against JSON schema (`schema/gst_schema.json`) using `jsonschema` package; errors result in thrown exception.

---

## 6. Frontend Behavior (from `client/`)
- Tabs: Upload, Dashboard, Settings, About.
- Upload tab auto-assigns platform based on selected tab; user can upload multiple files and remove/clear them.
- After backend response, displays summary stats (invoices, taxable value, tax, invoice value), preview table, JSON viewer, and anomaly list.
- Provides download buttons for JSON/Excel via `/api/gst/export/{json,xlsx}?fileId=...`.
- Dark theme defined in `src/App.css`/`index.css`.
- Uses environment variable `VITE_API_BASE_URL` (defaults to `http://localhost:4000`).

---

## 7. Sample Data & Tests
- Fixtures located at `server/tests/fixtures/`:
  - `amazon_oct.csv` – sample Amazon CSV.
  - `gstr1_amazon_oct.json` – expected GST JSON for tests.
- Tests:
  - `parserService.test.ts`: verifies aggregate calculations.
  - `gstMapper.test.ts`: payload hash, fallback GSTIN logic.
  - `gstProcessor.test.ts`: integration from processor to final payload.
  - `gstRoute.test.ts`: Supertest hitting Express endpoint with CSV upload.
- Coverage reports saved under `server/coverage/`.

---

## 8. Dependencies & Tooling
- Backend: Express 4, Multer, XLSX, fast-csv, jsonschema, pino logger, uuid, dotenv.
- Lint/format: ESLint, Prettier.
- Tests: Jest + ts-jest.
- Build: `tsc` with separate build config, `copy-assets.mjs` for copying config/schema files into `dist`.
- Frontend: React 18+, Vite, TypeScript, ESLint.

---

## 9. Observed Error Handling & Responses
- Missing files → 400 JSON `{ message, errors }`.
- Invalid platform metadata → thrown errors bubbles to Express error handler (500 by default).
- Export endpoints return 400 for missing `fileId`, 404 for unknown IDs.
- No authentication / authorization layer in current code.

---

## 10. Gaps / Considerations for Rewrite
- Current backend stores processed payloads in-memory (`Map`). No persistence across restarts.
- No background job queue; processing is synchronous.
- No database integration yet (new system will need Upload/Job/Audit tables).
- Schema validation relies on static JSON schema; we need to replicate/test parity.
- Need to ensure multi-platform upload semantics remain identical (platform assignment fallback logic).
- UI currently expects a single `/api/gst/process` endpoint; Python backend must either provide that or a backward-compatible wrapper.

---

This analysis completes Step 1 of the migration plan. It captures the essential behaviors and data requirements to replicate when building the Python FastAPI backend.






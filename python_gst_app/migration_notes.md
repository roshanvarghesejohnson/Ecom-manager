# Migration Notes – Node ➜ FastAPI

## Objectives
- Preserve API contracts consumed by the React frontend.
- Ensure generated GSTR-1 JSON matches the legacy sample payloads.
- Provide a reversible, low-downtime cutover plan.

## Recommended Timeline
1. **Week 0 – Readiness**
   - Finish backend feature parity & tests.
   - Finalize Docker images and CI pipelines.
   - Provision managed Postgres + secrets.
2. **Week 1 – Dual Run**
   - Deploy Python backend behind feature flag (e.g., `/api/gst-python`).
   - Mirror uploads from production to both stacks; compare payload hashes nightly.
   - Backfill database snapshots via Alembic migrations.
3. **Week 2 – Gradual Cutover**
   - Update frontend `VITE_API_BASE_URL` (feature flag) for internal users.
   - Monitor latency/error budgets, verify audit logs + exports.
   - Expand traffic percentage until 100% of writes hit Python service.
4. **Week 3 – Decommission**
   - Freeze Node backend, archive remaining payloads, and redirect `/api/gst/*` permanently.
   - Remove unused infrastructure (Node Docker image, PM2 scripts) once stability confirmed.

## Deployment Steps
1. Build and push Docker image:
   ```bash
   docker build -t registry.example.com/gstflow/backend:py .
   docker push registry.example.com/gstflow/backend:py
   ```
2. Apply Alembic migrations in production database:
   ```bash
   alembic upgrade head
   ```
3. Deploy Helm/Terraform (see `infra/` when ready) pointing to new image & secrets.
4. Update frontend environment to point at new base URL.

## Rollback Plan
- Keep Node service and database online during dual-run period.
- If errors spike, flip API gateway routing back to Node immediately.
- Re-run failed uploads through Node, record discrepancies, and create issue tickets.

## Data Considerations
- `processed_payloads` table stores raw, normalized, and final JSON; verify retention policies.
- Ensure time zones and date parsing remain identical (unit tests cover sample fixtures).
- Back up Postgres before schema migrations; store SQL dump for hotfix rollback.

## Observability & Security
- Enable structured logging (JSON) and ship to centralized sink.
- Wire FastAPI app to Prometheus via `/metrics` (future work).
- JWT auth is stubbed; integrate with existing IdP before exposing to external users.

## Checklist Before Cutover
- [ ] All unit/integration tests green (`pytest`).
- [ ] CI builds Docker image and pushes to registry.
- [ ] Frontend tested against new endpoints (manual + Cypress if available).
- [ ] Documentation shared with ops + support teams.
- [ ] Runbook updated with new alert sources and escalation paths.

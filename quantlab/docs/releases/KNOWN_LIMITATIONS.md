# QuantLab v0.9 RC2 – Known Limitations

**Version:** 0.9.0-rc2  
**Date:** 2026-08-29

---

## Intentional 501 Stubs

The following endpoints are fully contracted and registered but return
`501 Not Implemented` because the backend storage/compute layer is not yet
wired to the API service. These are **not** bugs — they are documented
scope boundaries for Beta.

| Domain | Endpoints | Reason |
|--------|-----------|--------|
| Datasets | `GET /api/v1/datasets`, `GET /api/v1/datasets/{id}` | DuckDB data-loader not yet connected |
| Evidence | `GET /api/v1/evidence`, `GET /api/v1/evidence/{id}` | Evidence store not yet connected |
| Evidence Explorer | All `/api/v1/evidence-explorer/*` | Evidence store not yet connected |
| Experiments | All `/api/v1/experiments/*` | Experiment engine not yet connected |
| Knowledge | `GET /api/v1/knowledge`, `GET /api/v1/knowledge/{id}` | Knowledge engine not yet connected |
| Knowledge Explorer | All `/api/v1/knowledge-explorer/*` | Knowledge engine not yet connected |
| Reports | `GET /api/v1/reports`, `GET /api/v1/reports/{id}` | Reporting backend not yet connected |
| Research (full) | All `/api/v1/research/*` | Research workflow engine not yet connected |
| Validations | All `/api/v1/validations/*` | Validation engine not yet connected |

---

## Live Endpoints (Beta Functional)

| Endpoint | Notes |
|----------|-------|
| `GET /api/v1/health` | Full liveness probe |
| `GET /api/v1/health/ready` | Full readiness probe |
| `GET /api/v1/health/ping` | Load-balancer ping |
| `GET /api/v1/dashboard/stats` | Returns zeroed counters (no DB) |
| `GET /api/v1/dashboard/research-progress` | Returns empty array |
| `GET /api/v1/dashboard/validation-status` | Returns status categories with 0 counts |
| `GET /api/v1/dashboard/evidence-summary` | Returns empty array |
| `GET /api/v1/dashboard/knowledge-growth` | Returns empty array |
| `GET /api/v1/notifications` | Returns empty array |

---

## Authentication

- All endpoints require authentication.
- Default auth provider in development: `composite` (API key + bearer token).
- No OAuth2 / SSO integration in RC2 (planned for post-Beta).
- Bearer token and API key stores are in-memory (no database persistence).

---

## Frontend Coverage Gate

The Studio vitest coverage threshold was set to 90% in RC2. Existing test files
may not yet meet this threshold. CI runs will surface gaps; individual test files
may need additional coverage in the first Beta sprint.

---

## Python Version Target

- `quantlab-api` `pyproject.toml` requires Python ≥ 3.12.
- The architecture review (CRITICAL-001) recommended aligning to ≥ 3.13.
- This is deferred to Beta+1 to avoid a forced Python upgrade mid-cycle.

---

## Performance

- Dashboard endpoints return static stubs — no real computation.
- Backend cold-start is fast (< 2 s) because no DB connections are initialised.
- Evidence store and knowledge engine performance benchmarks are deferred to Beta.

---

## Accessibility

Two blocking accessibility items remain open:
1. **A11Y-006** – Skip navigation link missing in `AppShell.tsx`.
2. **A11Y-017** – `prefers-reduced-motion` not honoured by Framer Motion animations.

See `ACCESSIBILITY_STATUS.md` for full detail.

---

*Last updated: 2026-08-29 by RC2 Release Engineering*

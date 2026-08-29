# QuantLab v0.9 RC2 – Changelog

**Version:** 0.9.0-rc2  
**Date:** 2026-08-29  
**Previous Release:** 0.9.0-rc1 (M013 audit milestone)

---

## [0.9.0-rc2] – 2026-08-29

### Added

#### Backend API – New Routers

All routers are authenticated (`get_current_user` dependency), emit request IDs,
and return `ApiResponse` envelopes.

- **`GET /api/v1/dashboard/stats`** – Dashboard aggregate statistics
- **`GET /api/v1/dashboard/research-progress`** – Monthly research progress series
- **`GET /api/v1/dashboard/validation-status`** – Validation outcome distribution
- **`GET /api/v1/dashboard/evidence-summary`** – Monthly evidence type summary
- **`GET /api/v1/dashboard/knowledge-growth`** – Monthly knowledge growth series
- **`GET /api/v1/datasets`** – Paginated dataset list (501 stub)
- **`GET /api/v1/datasets/{id}`** – Dataset by ID (501 stub)
- **`GET /api/v1/evidence`** – Paginated evidence list (501 stub)
- **`GET /api/v1/evidence/{id}`** – Evidence record by ID (501 stub)
- **`GET /api/v1/evidence-explorer/list`** – Filtered evidence list (501 stub)
- **`GET /api/v1/evidence-explorer/batch`** – Batch evidence fetch (501 stub)
- **`GET /api/v1/evidence-explorer/relationships`** – All relationships (501 stub)
- **`GET /api/v1/evidence-explorer/relationships/{id}`** – Record relationships (501 stub)
- **`GET /api/v1/evidence-explorer/graph`** – Relationship graph (501 stub)
- **`GET /api/v1/evidence-explorer/timeline`** – Event timeline (501 stub)
- **`GET /api/v1/evidence-explorer/stats`** – Explorer statistics (501 stub)
- **`GET /api/v1/evidence-explorer/filter-options`** – Filter dropdown data (501 stub)
- **`GET /api/v1/evidence-explorer/search`** – Full-text search (501 stub)
- **`POST /api/v1/evidence-explorer/compare`** – Evidence comparison (501 stub)
- **`GET /api/v1/evidence-explorer/{id}`** – Rich evidence record (501 stub)
- **`GET /api/v1/experiments`** – Paginated experiment list (501 stub)
- **`GET /api/v1/experiments/recent`** – Recent experiments (501 stub)
- **`GET /api/v1/experiments/{id}`** – Experiment by ID (501 stub)
- **`GET /api/v1/knowledge`** – Paginated knowledge list (501 stub)
- **`GET /api/v1/knowledge/{id}`** – Knowledge entry by ID (501 stub)
- **`GET /api/v1/knowledge-explorer/knowledge`** – Filtered knowledge list (501 stub)
- **`GET /api/v1/knowledge-explorer/knowledge/tags`** – Tag list (501 stub)
- **`GET /api/v1/knowledge-explorer/knowledge/stats`** – Summary statistics (501 stub)
- **`GET /api/v1/knowledge-explorer/knowledge/{id}`** – Knowledge detail (501 stub)
- **`GET /api/v1/knowledge-explorer/hypotheses`** – Hypothesis list (501 stub)
- **`GET /api/v1/knowledge-explorer/hypotheses/{id}`** – Hypothesis by ID (501 stub)
- **`GET /api/v1/knowledge-explorer/hypotheses/by-knowledge/{id}`** – Hypotheses by knowledge (501 stub)
- **`GET /api/v1/knowledge-explorer/programs`** – Research programs (501 stub)
- **`GET /api/v1/knowledge-explorer/programs/{id}`** – Program by ID (501 stub)
- **`GET /api/v1/knowledge-explorer/graph`** – Knowledge graph (501 stub)
- **`GET /api/v1/knowledge-explorer/graph/neighbors/{nodeId}`** – Graph neighbours (501 stub)
- **`GET /api/v1/knowledge-explorer/contradictions`** – Contradictions (501 stub)
- **`GET /api/v1/knowledge-explorer/contradictions/{id}`** – Contradiction by ID (501 stub)
- **`GET /api/v1/knowledge-explorer/charts/*`** – 5 chart endpoints (501 stubs)
- **`GET /api/v1/knowledge-explorer/saved-views`** – Saved views (501 stub)
- **`GET /api/v1/notifications`** – User notifications (returns empty list)
- **`GET /api/v1/reports`** – Paginated report list (501 stub)
- **`GET /api/v1/reports/{id}`** – Report by ID (501 stub)
- **`GET/POST/PATCH /api/v1/research/hypotheses*`** – Hypothesis CRUD (501 stubs)
- **`GET/POST/PATCH /api/v1/research/experiment-configs*`** – Config CRUD + estimate (501 stubs)
- **`GET /api/v1/research/features`** – Available features (501 stub)
- **`GET /api/v1/research/parameters`** – Default parameters (501 stub)
- **`GET/POST /api/v1/research/qualifications*`** – Qualification workflow (501 stubs)
- **`GET/POST /api/v1/research/executions*`** – Execution workflow (501 stubs)
- **`GET/POST /api/v1/research/evidence-reviews*`** – Evidence review workflow (501 stubs)
- **`GET/POST /api/v1/research/validation-reviews*`** – Validation review workflow (501 stubs)
- **`GET/POST /api/v1/research/reports*`** – Research report workflow (501 stubs)
- **`GET /api/v1/research/activity`** – Recent activity feed (501 stub)
- **`GET /api/v1/validations`** – Paginated validation list (501 stub)
- **`GET /api/v1/validations/{id}`** – Validation by ID (501 stub)

#### Tests

- **`tests/integration/test_routers.py`** – 60+ integration tests covering every new endpoint.
  Tests validate: HTTP status (200 or 501), ApiResponse envelope, input validation (422 on bad params).

#### Release Documentation

- `docs/releases/RC2_SUMMARY.md`
- `docs/releases/KNOWN_LIMITATIONS.md`
- `docs/releases/API_STATUS.md`
- `docs/releases/SECURITY_STATUS.md`
- `docs/releases/ACCESSIBILITY_STATUS.md`
- `docs/releases/PERFORMANCE_STATUS.md`
- `docs/releases/CHANGELOG_RC2.md`
- `docs/releases/BETA_READINESS.md`

### Changed

#### Version Bumps

| Package | From | To |
|---------|------|----|
| `quantlab` (root `package.json`) | `0.1.0` | `0.9.0-rc2` |
| `@quantlab/studio` | `0.1.0` | `0.9.0-rc2` |
| `@quantlab/web` | `0.1.0` | `0.9.0-rc2` |
| `quantlab-api` (`pyproject.toml` + `__init__.py`) | `0.1.0` | `0.9.0-rc2` |
| `ApiMeta.version` field default | `0.1.0` | Inherits from `__version__` |

#### Quality Gates

| Gate | RC1 | RC2 |
|------|-----|-----|
| `quantlab-api` coverage threshold | 85% | **90%** |
| Studio (Vitest) coverage threshold | None | **90%** (lines/functions/branches/statements) |

#### App Factory

- `app.py`: All 12 routers now registered under `settings.api_prefix` (`/api/v1`).
- `routers/__init__.py`: Updated to export all router modules.

### Fixed

- **HIGH-002** – Backend adapters previously crashed in BACKEND mode (no server running).
  All endpoints now return `501 Not Implemented` with a structured `ApiResponse` envelope
  instead of propagating raw HTTP errors.

### Not Changed (Intentional)

- No new product features introduced.
- No architectural changes.
- No new external dependencies added.
- Frontend adapter contracts unchanged (backend routers match existing contracts exactly).

---

*Generated: 2026-08-29 | QuantLab Release Engineering*

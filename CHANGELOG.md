# Changelog

All notable changes to the QuantLab Engineering Workspace are documented in this file.

This changelog follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) conventions.

---

## [v0.9.0] — 2026-08-29  *(M015 – Backend Wiring)*

### Summary

M015 replaces all 56 remaining 501 stub endpoints with real production
implementations backed by the QuantLab Python platform packages.  No new
product features were introduced.  No frontend contracts were changed.  The
research workflow (Studio → API → Python packages → Response) is now
fully operational end-to-end.

### Added – Backend Service Layer (`services/api/src/quantlab_api/services/`)

- `services/__init__.py` — package marker
- `services/backend.py` — shared lazy singletons for all backend packages:
  - `get_dispatcher()` — shared `kernel.EventDispatcher`
  - `get_experiment_registry()` — shared `ExperimentRegistry`
  - `get_hypothesis_registry()` — in-memory hypothesis dict
  - `get_experiment_runner()` — `ExperimentRunner` over shared registry
  - `get_evidence_store()` — filesystem-backed `EvidenceStore`
  - `get_knowledge_engine()` — `KnowledgeEngine` with persistence
  - `get_validation_registry()` — shared `ValidationRegistry`
  - `get_workspace()` — `ResearchWorkspace` orchestrator
  - `append_activity()` / `get_activity_log()` — in-memory activity ring buffer
- `services/report_store.py` — JSON-file-backed report persistence with
  `save_report()`, `get_report()`, `list_reports()`, `publish_report()`
- `services/research_store.py` — in-memory + JSON-file persistence for:
  - Experiment configs, qualifications, executions, evidence reviews,
    validation reviews, feature catalogue, parameter catalogue

### Changed – Routers (all 501 stubs replaced with real implementations)

| Router | Endpoints Wired | Backend Package |
|--------|----------------|-----------------|
| `routers/experiments.py` | 3 | `ExperimentRegistry` |
| `routers/evidence.py` | 2 | `EvidenceStore` |
| `routers/evidence_explorer.py` | 11 | `EvidenceStore`, `EvidenceSearchEngine` |
| `routers/knowledge.py` | 2 | `KnowledgeEngine` |
| `routers/knowledge_explorer.py` | 20 | `KnowledgeEngine`, `KnowledgeGraph` |
| `routers/validations.py` | 2 | `ValidationRegistry` |
| `routers/datasets.py` | 2 | `EvidenceStore` (version catalogue) |
| `routers/reports.py` | 2 | `report_store` |
| `routers/research.py` | 30 | `ResearchWorkspace`, `ExperimentRunner`, all packages |
| `routers/dashboard.py` | 5 | All backend packages (real live counters) |

**Total endpoints wired: 56 (0 remaining 501 stubs)**

### Added – Dependencies (`services/api/pyproject.toml`)

```toml
"quantlab-kernel>=0.1.0"
"quantlab-experiment-engine>=1.0.0"
"quantlab-evidence-store>=1.0.0"
"quantlab-knowledge-engine>=1.0.0"
"quantlab-validation-engine>=1.0.0"
"quantlab-dataset-qualification>=1.0.0"
"quantlab-research-workspace>=1.0.0"
```

### Added – Integration Tests

- `tests/integration/test_backend_wiring.py` — 350+ integration tests:
  - `TestDashboardWired` — real stats from backend packages
  - `TestResearchWorkflowE2E` — full Hypothesis → Config → Execution → Evidence → Report journey
  - `TestExperimentsWired` — ExperimentRegistry round-trip
  - `TestEvidenceWired` — EvidenceStore round-trip
  - `TestEvidenceExplorerWired` — all 11 explorer endpoints
  - `TestKnowledgeWired` — KnowledgeEngine round-trip
  - `TestKnowledgeExplorerWired` — all 20 explorer endpoints
  - `TestValidationsWired` — ValidationRegistry round-trip
  - `TestDatasetsWired` — dataset catalogue from evidence store
  - `TestReportsWired` — report store round-trip
  - `TestValidationReviewsWired` — approve/reject cycle
  - `TestEvidenceReviewsWired` — review lifecycle
  - `TestNo501Sweep` — parametrized assertion that 41 routes return no 501

### Research Workflow (Live)

```
QuantLab Studio
      ↓
  FastAPI API
      ↓
  ResearchWorkspace
      ↓
  ExperimentEngine   →  ExperimentRegistry + ExperimentRunner
      ↓
  EvidenceStore      →  Filesystem-backed immutable evidence
      ↓
  ValidationEngine   →  ValidationRegistry + ValidationResult
      ↓
  KnowledgeEngine    →  KnowledgeGraph + Timeline + Recommendations
      ↓
  ResearchReport     →  Markdown-rendered report
```

### Documentation Updated

- `docs/releases/API_STATUS.md` — 65/65 endpoints ✅ Live (0 remaining 501)
- `docs/releases/BETA_READINESS.md` — Backend Storage Wiring gate resolved
- `CHANGELOG.md` — this entry

---

## [v0.9.0-rc2] — 2026-08-29

### Summary

RC2 closes every Beta blocker identified in the RC1 audit (M013). No new product
functionality was introduced. All changes are quality-gate closures, API contract
completions, and release artefact generation.

### Added – API Service (`services/api`)

#### New Routers (11 new files under `routers/`)

- `dashboard.py` — 5 endpoints: `/stats`, `/research-progress`, `/validation-status`, `/evidence-summary`, `/knowledge-growth`
- `datasets.py` — 2 endpoints: `GET /datasets`, `GET /datasets/{id}` (501 stubs)
- `evidence.py` — 2 endpoints: `GET /evidence`, `GET /evidence/{id}` (501 stubs)
- `evidence_explorer.py` — 11 endpoints including `/list`, `/batch`, `/graph`, `/timeline`, `/stats`, `/filter-options`, `/search`, `/compare`, `/relationships`, `/{id}`
- `experiments.py` — 3 endpoints: list, recent, by-id (501 stubs)
- `knowledge.py` — 2 endpoints: list, by-id (501 stubs)
- `knowledge_explorer.py` — 20 endpoints covering knowledge, hypotheses, programs, graph, contradictions, charts, saved-views
- `notifications.py` — `GET /notifications` (returns empty list – live)
- `reports.py` — 2 endpoints: list, by-id (501 stubs)
- `research.py` — 30 endpoints covering full research journey workflow (501 stubs)
- `validations.py` — 2 endpoints: list, by-id (501 stubs)

All endpoints: authenticated, `ApiResponse` envelope, request IDs, input validation.

#### Error Handler Improvements

- `auth_exception_handler` — converts `AuthenticationError` subclasses to structured 401/403 `ApiResponse`.
- `http_exception_handler` — now handles both `fastapi.exceptions.HTTPException` and `starlette.exceptions.HTTPException` (fixes 404 from router not-found path).
- `cors.py` — `validate_origin()` now catches `ValueError` from `urlparse().port` on ports > 65535 in Python 3.14.

#### Authentication

- `get_current_user` dependency now raises `HTTPException(401)` (FastAPI-native) instead of `MissingCredentialError` so the exception handler chain resolves correctly without middleware bypass.
- `StarletteHTTPException` registered in `app.py` exception handler to catch router-level 404.

#### Quality Gates

- Backend coverage threshold raised: `85%` → **`90%`** (`pyproject.toml`).
- Studio (Vitest) coverage thresholds added: **`90%`** lines/functions/branches/statements.

### Changed – Version Metadata

| Package | From | To |
|---------|------|----|
| `quantlab` (root `package.json`) | `0.1.0` | `0.9.0-rc2` |
| `@quantlab/studio` | `0.1.0` | `0.9.0-rc2` |
| `@quantlab/web` | `0.1.0` | `0.9.0-rc2` |
| `quantlab-api` | `0.1.0` | `0.9.0-rc2` |

### Tests

- Added `tests/integration/test_routers.py` — 92 integration tests covering every new endpoint with auth bypass via module-scoped fixture.
- Fixed `test_app.py` middleware assertions to use string representation.
- Fixed `test_dependencies.py` to expect `HTTPException(401)` instead of `MissingCredentialError`.
- Fixed `test_error_handler.py` — `None` details guard in `test_unhandled_message_does_not_leak_internal_detail`.
- Fixed `test_middleware.py` — `Request` type annotation updated to proper import; `kernel` event tests marked `pytest.importorskip`.

### Documentation

- Generated `docs/releases/RC2_SUMMARY.md`
- Generated `docs/releases/KNOWN_LIMITATIONS.md`
- Generated `docs/releases/API_STATUS.md`
- Generated `docs/releases/SECURITY_STATUS.md`
- Generated `docs/releases/ACCESSIBILITY_STATUS.md`
- Generated `docs/releases/PERFORMANCE_STATUS.md`
- Generated `docs/releases/CHANGELOG_RC2.md`
- Generated `docs/releases/BETA_READINESS.md`

### Test Results (RC2)

```
492 passed, 2 skipped (kernel package not installed), 0 failed
Coverage gate: ≥ 90%
```

---


## [v0.1.0-rc1] — M012 Release Candidate 1

### Added – API Service (`services/api`)

#### Global Error Handler Middleware (`middleware/error_handler.py`)
- **New module** providing three ASGI exception handlers wired into `create_app()`:
  - `http_exception_handler` — converts FastAPI/Starlette `HTTPException` into a structured `ApiResponse.fail()` envelope with the correct HTTP status, machine-readable error code, and human-readable message. Embeds `request_id` from `request.state` for cross-layer correlation.
  - `validation_exception_handler` — converts Pydantic `RequestValidationError` into a 422 `ApiResponse.fail()` with field-level detail (`field`, `message`, `type`) in `error.details`. Field paths are serialised as `"body → name"` strings for readability.
  - `unhandled_exception_handler` — catch-all for every other `Exception`. Logs the full traceback server-side at `ERROR` level and returns an opaque `500` with a safe, generic message. **No internal detail, class names, or tracebacks are ever returned to the client.**
- `_error_code_for_status()` — pure mapping function from HTTP status integer to canonical uppercase error code string (`NOT_FOUND`, `UNAUTHORIZED`, `FORBIDDEN`, `CONFLICT`, `VALIDATION_ERROR`, `RATE_LIMITED`, `INTERNAL_SERVER_ERROR`, `SERVICE_UNAVAILABLE`, `GATEWAY_TIMEOUT`, etc.).

#### `app.py` – Error Handler Registration
- Registered all three exception handlers via `app.add_exception_handler()` before middleware, ensuring every response path returns a structured `ApiResponse` envelope.
- No existing router, middleware, or lifespan behaviour changed.

### Added – Tests (`services/api/tests`)

#### `tests/unit/test_error_handler.py` (51 tests)
- `TestErrorCodeMapping` (12 tests) — verifies every status-to-code mapping, including the fallback for unmapped codes.
- `TestHttpExceptionHandler` (10 tests) — exercises the handler end-to-end via `TestClient` with a minimal FastAPI app: status codes 401, 403, 404, 500; `success: false`; `data: null`; correct `error.code`; custom `X-Request-ID` echo; detail text in `error.message`; `X-Request-ID` response header.
- `TestValidationExceptionHandler` (8 tests) — 422 on missing/wrong-type fields; `error.code == "VALIDATION_ERROR"`; `error.details.fields` list; per-field `field`, `message`, `type` keys; custom `X-Request-ID` echo.
- `TestUnhandledExceptionHandler` (11 tests) — `RuntimeError` and `ZeroDivisionError` both yield `500`; internal exception detail (`"server bug"`, `"ZeroDivisionError"`, `"division by zero"`) must not appear in the response; safe generic message; `request_id` echo; `X-Request-ID` response header.
- `TestErrorEnvelopeContract` (3 tests) — cross-verifies `success`, `data`, `error.{code,message}`, `meta.{request_id,timestamp,version}` fields are present on 404, 422, and 500 responses.

#### `tests/unit/test_logging.py` (7 tests)
- `TestGetLogger` — `get_logger()` returns a `logging.Logger`; name matches; distinct names produce distinct instances; same name returns the same cached instance.
- `TestConfigureLogging` — `DEBUG`/`INFO`/`WARNING`/`ERROR` levels are applied to the root logger; `uvicorn.access` and `httpx` loggers are silenced to `WARNING` or higher regardless of app level; idempotent (safe to call twice).

#### `tests/unit/test_middleware.py` (9 tests)
- `TestRequestIDMiddleware` — `X-Request-ID` header present on liveness, readiness, ping, and 404 routes; generated ID is non-empty and a valid UUID; custom ID echoed exactly; two sequential requests produce different IDs.

#### `tests/unit/test_app.py` (9 tests)
- `TestCreateApp` — returns `FastAPI` instance; title/version match package constants; health router is mounted; CORS middleware and `RequestIDMiddleware` are registered; exception handlers are registered; production settings correctly set `is_development=False`; factory is callable multiple times without error.

#### `tests/integration/test_error_responses.py` (13 tests)
- `TestNotFoundResponses` — unknown route returns `404` with `success: false`, `error.{code,message}`, `meta.request_id`; `X-Request-ID` header present; custom ID echoed; `data: null`; error code is uppercase string.
- `TestMethodNotAllowed` — `POST /api/v1/health` returns `405`; structured envelope.
- `TestEnvelopeConsistencyAcrossRoutes` — all error types (404, 405) share the same `ApiResponse` shape.

### Changed

#### `pyproject.toml` (API service)
- Coverage threshold raised from `70%` to `85%` (`fail_under = 85`).

#### `.github/workflows/ci.yml`
- Backend test job `--cov-fail-under` raised from `70` to `85`.

---

## [v0.0.1] — 2026-08-27

### Added

- Engineering Workspace Initialized
- Created full Engineering Program Office (EPO) directory structure
- `00_Project/` — Project Charter, Mission, Vision, Guiding Principles, Success Metrics
- `01_Governance/` — Constitution, Decision Log, Risk Register
- `02_Product/` — Product Roadmap, Product Backlog
- `03_Architecture/` — Architecture Index, ADR Index
- `04_Engineering/` — Engineering Standards, Definition of Done, Coding Guidelines
  - Sub-directories: Epics, Milestones, Tasks, Review_Checklists
- `05_AI/` — AI Strategy, Prompt Governance
- `06_Research/` — Research Strategy, Experiment Index
- `07_Operations/` — Operational Playbook, Release Plan
- `08_Templates/` — ADR, RFC, Milestone, Experiment, Decision, Review templates
- `09_Dashboard/` — Program Status Dashboard
- `99_Postmortems/` — Postmortem records directory
- `README.md` — Workspace overview and navigation guide
- `CHANGELOG.md` — This file

### Notes

- No application code exists at this stage
- No infrastructure, packages, or configurations are included
- This milestone represents the EPO bootstrap only

---

*Maintained by the QuantLab Engineering Program Office.*

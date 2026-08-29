# Test Review — QuantLab RC1 → Beta

**Document:** TEST-AUDIT-001  
**Milestone:** M013 – System Architecture & Release Readiness Audit  
**Auditor:** Staff QA Engineer  
**Date:** 2026-08  
**Status:** Final  

---

## 1. Executive Summary

QuantLab's test suite is comprehensive and well-structured. Python package coverage targets of ≥95% are set per-package and enforced in CI. The integration layer tests for the Studio frontend are thorough. The primary gaps are: no frontend coverage floor enforcement in CI, inconsistent backend API coverage thresholds, absence of performance benchmarks, and missing end-to-end integration tests for the BACKEND mode data path.

---

## 2. Coverage Analysis

### 2.1 Python Packages (Target: ≥95%)

| Package | Test Files | Key Scenarios | Status |
|---------|-----------|---------------|--------|
| `quantlab-kernel` | 20 files (events, logging, config) | Dispatcher, middleware, thread safety, filter, history, publisher | ✅ ≥95% enforced |
| `quantlab-data-loader` | 4 files | CSV load, bad schema, missing values, fixtures | ✅ ≥95% enforced |
| `quantlab-features` | 3 files | SMA calculation, edge cases | ✅ ≥95% enforced |
| `quantlab-reporting` | 3 files | Markdown generation | ✅ ≥95% enforced |
| `quantlab-dataset-qualification` | 8 files | Checks, qualifier, report, status, statistics | ✅ ≥95% enforced |
| `quantlab-experiment-engine` | 14 files | Lifecycle, artifacts, runner, status, registry, summary, coverage supplement | ✅ ≥95% enforced |
| `quantlab-evidence-store` | 12 files | Store, registry, search, query, relationships, checksum, summary | ✅ ≥95% enforced |
| `quantlab-knowledge-engine` | 14 files | Engine, graph, confidence, timeline, recommendations, search, relationships | ✅ ≥95% enforced |
| `quantlab-validation-engine` | 12 files | Validation, request, result, metadata, registry, status, lifecycle | ✅ ≥95% enforced |
| `quantlab-research-workspace` | 7 files | Workspace orchestration, report, exceptions, coverage supplement | ✅ ≥95% enforced |

**Total Python test files across packages: ~97** 

### 2.2 FastAPI Backend (Target: ≥85%)

| Category | Test Files | Scenarios |
|----------|-----------|-----------|
| Unit | 6 files (app, config, error_handler, logging, middleware, models) | App factory, settings, handlers |
| Integration | 2 files (health, error_responses) | Liveness, readiness, ping, error shapes |

**Finding [TEST-001] ⚠️ MEDIUM:** CI uses `--cov-fail-under=85` but `release.yml` uses `70`. (See DEBT-002.)

**Finding [TEST-002] ⚠️ LOW:** No domain endpoint tests exist because endpoints aren't implemented. When implemented, integration tests must cover: pagination, error shapes, 404 handling, CORS headers.

### 2.3 Studio Frontend (No Floor Enforced)

| Test File | What It Covers |
|-----------|---------------|
| `api-client.test.ts` | HTTP client — retry policy, timeout, error mapping, convenience methods |
| `errors.test.ts` | `QuantLabApiError`, `normaliseError`, `codeFromStatus`, `errorFromResponse` |
| `env.test.ts` | `getDataSourceMode`, `setDataSourceMode`, `isLiveBackend` |
| `adapter-mock.test.ts` | All mock adapter wiring (experiments → research) |
| `api-integration.test.ts` | Full stack: env → adapter → domain function → response |
| `mock-services.test.ts` | Mock service layer |
| `evidence-explorer.test.ts` | Evidence explorer adapter |
| `knowledge-explorer.test.ts` | Knowledge explorer adapter |
| `research-journey.test.ts` | Research journey adapter |
| `utils.test.ts` | Utility functions |

**Total: 10 test files.**

**Finding [TEST-003] 🔴 CRITICAL:** No coverage threshold is set in `vitest.config.ts`. CI collects coverage but does not fail on low percentages. The engineering standard states ≥75% but it is not enforced. This is the most urgent test infrastructure gap.

**Finding [TEST-004] ⚠️ HIGH:** There are no tests for:
- React components (no `@testing-library/react` tests for any UI component)
- TanStack Query hooks
- Zustand store actions
- `AppShell`, `Sidebar`, `TopBar`, `CommandPalette` behaviour
- Page-level rendering (`/experiments`, `/evidence`, `/knowledge`)

The current test suite covers the API integration layer (infrastructure) but has zero UI component coverage. For a research workbench this is an acceptable Beta trade-off, but the gap should be tracked.

---

## 3. Test Structure & Organisation

### 3.1 Python Test Structure

**Finding [TEST-005] ✅ GOOD:** Python test files follow a consistent naming convention (`test_<module>.py`), use `conftest.py` for fixtures, and are organised per package under `tests/`. Test functions follow `test_<what>_<condition>_<expected>` where applicable.

**Finding [TEST-006] ✅ GOOD:** Coverage supplement files (`test_coverage_supplement.py`) are used appropriately to target specific branches in complex modules (e.g., `summary.py`, `registry.py`). This is a mature pattern — supplemental tests are clearly labelled and don't duplicate existing assertions.

**Finding [TEST-007] ⚠️ MEDIUM:** The kernel's `coverage.report` config in `pyproject.toml` explicitly omits `src/kernel/logging/*` and `src/kernel/config/*`:
```toml
[tool.coverage.report]
omit = [
  "src/kernel/logging/*",
  "src/kernel/config/*",
]
```
These modules are omitted presumably because they were pre-existing and not under active test in the current milestone. The omit should be removed and full coverage achieved before Beta.

**Finding [TEST-008] ⚠️ LOW:** `test_thread_safety.py` exists in both `kernel/tests/` and `kernel/tests/events/`. Ensure these test different modules and are not duplicated scenarios.

### 3.2 Frontend Test Structure

**Finding [TEST-009] ✅ GOOD:** All Studio tests in `src/test/` use a consistent `setup.ts` (`@testing-library/jest-dom` matchers), `jsdom` environment, and Vitest globals.

**Finding [TEST-010] ⚠️ MEDIUM:** `adapter-mock.test.ts` tests that mock adapters call the correct underlying service methods. It does not test the data transformation or domain logic. If a mock service is updated and returns a different shape, the adapter test will still pass because it only checks method delegation, not data correctness.

---

## 4. Missing Test Scenarios

### 4.1 Backend API

| Missing Scenario | Risk if Missing |
|-----------------|----------------|
| Request ID propagation (middleware-level) | HIGH — tracing contract not verified |
| CORS preflight response headers | HIGH — CORS configuration not tested |
| Concurrent request handling (thread safety) | MEDIUM |
| Response envelope shape for all status codes | MEDIUM |
| Settings validation with invalid env values | MEDIUM |
| Docker health check endpoint format | LOW |

### 4.2 Python Packages

| Missing Scenario | Package | Risk |
|-----------------|---------|------|
| Evidence store with 1,000+ files (performance test) | `evidence-store` | MEDIUM |
| Concurrent writes to `EvidenceStore` | `evidence-store` | HIGH (filesystem locks?) |
| `KnowledgeGraph` traversal with large graphs (>100 nodes) | `knowledge-engine` | MEDIUM |
| `ExperimentRunner` interruption mid-run (SIGINT simulation) | `experiment-engine` | LOW |
| `ResearchWorkspace` full end-to-end with real filesystem | `research-workspace` | LOW (RP-001 covers this) |

### 4.3 Research Programs

| Missing Scenario | Risk |
|-----------------|------|
| RP-001 tests against multiple dataset versions | MEDIUM |
| RP-001 hypothesis rejection path | MEDIUM |
| Cross-program knowledge contradictions | LOW |

### 4.4 Frontend

| Missing Scenario | Risk |
|-----------------|------|
| React components render correctly | HIGH (no UI tests) |
| TanStack Query hooks refetch on stale data | MEDIUM |
| `ApiErrorBoundary` catches and displays errors | HIGH |
| `CommandPalette` keyboard navigation | MEDIUM |
| Theme switching (dark ↔ light) persistence | LOW |
| `DebugPanel` Shift+D toggle | LOW |

---

## 5. Potentially Flaky Tests

**Finding [TEST-011] ⚠️ MEDIUM:** `api-client.test.ts` contains a 500-retry test with `15_000` ms timeout:
```typescript
it("retries on 500 up to retryAttempts times", async () => {
  // ...
}, 15_000);
```
The retry test uses real `sleep()` calls with exponential backoff (300ms, 600ms). In a slow CI environment, this could approach the timeout limit. The test should mock `sleep` to avoid real delays:
```typescript
vi.mock("@/lib/api/client", async (importOriginal) => ({
  ...await importOriginal(),
  sleep: vi.fn().mockResolvedValue(undefined),
}));
```

**Finding [TEST-012] ⚠️ LOW:** Thread safety tests in `kernel/tests/test_thread_safety.py` create multiple threads. These tests may be non-deterministic under high CI load. Ensure assertions use thread-safe counters (e.g., `threading.Semaphore`) rather than `time.sleep`-based synchronisation.

---

## 6. Slow Tests

**Finding [TEST-013] ⚠️ MEDIUM:** The `test-pipeline` CI job installs 5 packages and runs 5 test suites sequentially in a single job. Any single slow test (e.g., a filesystem test with many iterations) blocks all subsequent packages. Package-level parallelism (matrix strategy) would reduce this risk.

**Finding [TEST-014] ⚠️ LOW:** No `@pytest.mark.slow` markers are applied in the current test suite, making it impossible to selectively skip slow tests during local development. The marker is defined in `pytest.ini` but unused.

---

## 7. Test Recommendations

### Priority 1 (Before Beta)

1. **Add Vitest coverage threshold** (`thresholds: { lines: 75 }` in `vitest.config.ts`) and enforce in CI
2. **Add `ApiErrorBoundary` render test** — verify it catches `QuantLabApiError` and renders error state
3. **Remove kernel coverage omit** for `logging/*` and `config/*` and achieve ≥95% on full module
4. **Mock sleep in retry tests** to prevent flakiness in slow CI environments

### Priority 2 (M014)

5. **Add React component tests** for `AppShell`, `Sidebar`, `EvidenceCard`, `KnowledgeCard`
6. **Add TanStack Query hook tests** for `useExperiments`, `useDashboard`
7. **Add concurrent write test** for `EvidenceStore`
8. **Add matrix CI** for Python packages (parallel, isolated per-package)
9. **Add backend CORS and request-ID propagation tests**
10. **Add `@pytest.mark.slow` markers** and `--skip-slow` option for local dev

### Priority 3 (M015+)

11. Performance benchmark suite for `EvidenceStore` with large corpora
12. Property-based testing (Hypothesis library) for domain model validation
13. Contract tests between frontend adapters and backend endpoints (Pact)
14. Visual regression tests for Studio UI components (Chromatic or Percy)

---

## 8. Test Review Summary

| Category | Score | Notes |
|----------|-------|-------|
| Python package coverage | 🟢 Excellent | ≥95% enforced per package in CI |
| Backend API tests | 🟡 Good | ≥85% enforced; domain endpoints missing |
| Frontend integration tests | 🟡 Good | API layer well tested; UI components not tested |
| Frontend coverage enforcement | 🔴 Missing | No floor set in CI |
| Test organisation | 🟢 Excellent | Consistent naming, fixtures, supplements |
| Missing scenarios | 🟡 Moderate | UI components, concurrent writes, performance |
| Flaky test risk | 🟡 Low | One retry test uses real delays |
| Slow test management | 🟡 Moderate | Markers defined but unused |

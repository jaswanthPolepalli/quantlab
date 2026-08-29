# QuantLab M014 – Internal Beta Bug Register

**Program:** M014 – Internal Beta Research Validation Program  
**Version:** QuantLab v0.9.0-rc2  
**Date:** 2026-08-29  
**Maintainer:** Principal QA Engineer  

---

## Summary

| Severity | Count | Open | Resolved |
|----------|-------|------|----------|
| 🔴 CRITICAL | 6 | 6 | 0 |
| 🟠 HIGH | 9 | 9 | 0 |
| 🟡 MEDIUM | 12 | 12 | 0 |
| 🟢 LOW | 7 | 7 | 0 |
| **Total** | **34** | **34** | **0** |

---

## CRITICAL Issues

---

### BUG-001

**ID:** BUG-001  
**Severity:** 🔴 CRITICAL  
**Area:** Authentication / API  
**Status:** Open  
**Source:** SEC-AUDIT-001 § 3  

**Title:** All domain API endpoints return 501 Not Implemented — no functional backend integration

**Steps to Reproduce:**
1. Start the QuantLab API service (`uvicorn quantlab_api.main:app`)
2. Authenticate with a valid API key or Bearer token
3. Send `GET /api/v1/experiments`
4. Observe response

**Expected:** A list of experiments (empty or populated) with HTTP 200  
**Actual:** HTTP 501 Not Implemented — `{"success": false, "error": {"code": "NOT_IMPLEMENTED", ...}}`  

**Impact:** The entire research lifecycle — experiment creation, evidence retrieval, knowledge updates, validation, and reports — cannot be exercised through the API in BACKEND mode. The Studio is functionally driven by mock data only. This means zero real end-to-end research workflow validation is possible against the live API.

**Affected Endpoints:**
- `GET/POST /api/v1/experiments*`
- `GET/POST /api/v1/evidence*`
- `GET/POST /api/v1/knowledge*`
- `GET/POST /api/v1/validations*`
- `GET/POST /api/v1/reports*`
- `GET/POST /api/v1/research*`
- `GET/POST /api/v1/datasets*`
- `GET/POST /api/v1/evidence-explorer*`
- `GET/POST /api/v1/knowledge-explorer*`

**Screenshot Placeholder:** `[BUG-001-api-501.png]`

**Recommendation:** Wire the Python domain packages (`quantlab-experiment-engine`, `quantlab-evidence-store`, `quantlab-knowledge-engine`, `quantlab-validation-engine`, `quantlab-reporting`, `quantlab-research`) to their corresponding FastAPI routers. This is the single highest-priority item blocking all Beta research workflow validation.

---

### BUG-002

**ID:** BUG-002  
**Severity:** 🔴 CRITICAL  
**Area:** Accessibility — Shell  
**Status:** Open  
**Source:** A11Y-AUDIT-001 §2.2, A11Y-006  

**Title:** Skip navigation link absent — keyboard users cannot bypass sidebar on every page

**Steps to Reproduce:**
1. Open QuantLab Studio in a browser
2. Navigate to any page
3. Press Tab from the browser address bar
4. Observe focus traversal sequence

**Expected:** First Tab stop is a visible "Skip to main content" link that jumps focus to `#main-content`  
**Actual:** First Tab stop is the first sidebar navigation item; user must tab through all sidebar links on every page load to reach main content

**WCAG Criterion:** 2.4.1 Bypass Blocks (Level A)  
**Screenshot Placeholder:** `[BUG-002-skip-nav-missing.png]`

**Recommendation:** Add `<SkipNav href="#main-content" />` to the top of `AppShell.tsx`. The `SkipNav` component already exists at `components/a11y/SkipNav.tsx` — only the rendering call is missing. Estimated effort: 30 minutes.

---

### BUG-003

**ID:** BUG-003  
**Severity:** 🔴 CRITICAL  
**Area:** Accessibility — Animation  
**Status:** Open  
**Source:** A11Y-AUDIT-001 §3, A11Y-017  

**Title:** Framer Motion animations play unconditionally — `prefers-reduced-motion` not respected

**Steps to Reproduce:**
1. On macOS: System Preferences → Accessibility → Display → Enable "Reduce Motion"
2. Open QuantLab Studio
3. Navigate between pages
4. Observe page transition animations

**Expected:** Animations are disabled or imperceptibly short when OS reduced-motion preference is active  
**Actual:** Full opacity/translate animations play regardless of user OS preference

**WCAG Criterion:** 2.3.3 Animation from Interactions (Level AAA), 2.1.1 Keyboard (implicit vestibular risk)  
**Screenshot Placeholder:** `[BUG-003-reduced-motion.png]`

**Recommendation:** Apply `useReducedMotion()` hook from Framer Motion in `AppShell.tsx` and `Sidebar.tsx`. Alternatively add CSS `@media (prefers-reduced-motion: reduce)` block in `globals.css`. Estimated effort: 2–4 hours.

---

### BUG-004

**ID:** BUG-004  
**Severity:** 🔴 CRITICAL  
**Area:** Security — CI  
**Status:** Open  
**Source:** SEC-AUDIT-001 §6.1, SEC-016  

**Title:** No automated Python dependency vulnerability scanning in CI pipeline

**Steps to Reproduce:**
1. Review `.github/workflows/ci.yml`
2. Search for `pip-audit`, `safety`, or `dependabot` configuration
3. Observe absence of vulnerability scanning step

**Expected:** CI pipeline runs `pip-audit` and fails on known high/critical CVEs  
**Actual:** No dependency vulnerability scanning is performed; CVEs in `fastapi`, `pydantic`, `uvicorn`, `duckdb`, `polars` would go undetected

**Screenshot Placeholder:** `[BUG-004-no-pip-audit.png]`

**Recommendation:** Add to CI: `pip install pip-audit && pip-audit --fail-on vuln`. Manual interim action: run `pip-audit` in `services/api/` before Beta tag is cut.

---

### BUG-005

**ID:** BUG-005  
**Severity:** 🔴 CRITICAL  
**Area:** Security — CI  
**Status:** Open  
**Source:** SEC-AUDIT-001 §6.2, SEC-017  

**Title:** No automated Node.js dependency vulnerability scanning in CI pipeline

**Steps to Reproduce:**
1. Review `.github/workflows/ci.yml`
2. Search for `pnpm audit` step
3. Observe absence

**Expected:** CI pipeline runs `pnpm audit --audit-level high` and fails on high/critical CVEs  
**Actual:** No Node dependency vulnerability scanning performed

**Screenshot Placeholder:** `[BUG-005-no-pnpm-audit.png]`

**Recommendation:** Add `pnpm audit --audit-level=high` as a CI step in the Node test job. Run manually from `quantlab/` root before Beta tag.

---

### BUG-006

**ID:** BUG-006  
**Severity:** 🔴 CRITICAL  
**Area:** Architecture — Python API  
**Status:** Open  
**Source:** ARCH-AUDIT-001 §2.3, CRITICAL-001  

**Title:** Python version target mismatch — `quantlab-api` targets Python 3.12 while all domain packages require 3.13

**Steps to Reproduce:**
1. Open `quantlab/services/api/pyproject.toml`
2. Inspect `requires-python = ">=3.12"`
3. Open any domain package `pyproject.toml` (e.g., `packages/kernel/`)
4. Inspect `requires-python = ">=3.13"`

**Expected:** Consistent Python version target across all packages  
**Actual:** `quantlab-api` allows Python 3.12 while domain packages require 3.13+; a Python 3.12 installation would install the API but fail on domain package imports

**Screenshot Placeholder:** `[BUG-006-python-version-mismatch.png]`

**Recommendation:** Update `services/api/pyproject.toml`: set `requires-python = ">=3.13"` and update `ruff.target-version`, `black.target-version`, `mypy.python_version` to `py313`/`3.13`.

---

## HIGH Issues

---

### BUG-007

**ID:** BUG-007  
**Severity:** 🟠 HIGH  
**Area:** API — Routing  
**Status:** Open  
**Source:** API-AUDIT-001 §3.1, API-002  

**Title:** FastAPI path conflict — `/experiments/recent` will be shadowed by `/{id}` route

**Steps to Reproduce:**
1. Review `services/api/src/quantlab_api/routers/experiments.py`
2. Check registration order of `@router.get("/{id}")` vs `@router.get("/recent")`
3. Call `GET /api/v1/experiments/recent`

**Expected:** Returns a list of recent experiments  
**Actual:** FastAPI interprets `recent` as a path parameter value for `{id}`, returning a 404 or incorrect response

**Screenshot Placeholder:** `[BUG-007-route-conflict.png]`

**Recommendation:** Register the `/recent` route **before** the `/{id}` route in `experiments.py`. This is a well-known FastAPI ordering requirement.

---

### BUG-008

**ID:** BUG-008  
**Severity:** 🟠 HIGH  
**Area:** API — Live Execution  
**Status:** Open  
**Source:** API-AUDIT-001 §3.5, API-006  

**Title:** `runLiveExecution()` frontend contract requires streaming (SSE/WebSocket) — no design exists

**Steps to Reproduce:**
1. Review `apps/studio/src/lib/api/adapters/types.ts` — `ResearchAdapter.runLiveExecution()`
2. Observe callback-based signature: `onUpdate`, `onLog`
3. Review `services/api/src/quantlab_api/routers/research.py`
4. No SSE or WebSocket endpoint exists

**Expected:** A designed and documented SSE or WebSocket endpoint for live experiment execution streaming  
**Actual:** No streaming transport design exists; the frontend contract cannot be satisfied by a standard REST endpoint

**Screenshot Placeholder:** `[BUG-008-live-execution-design-gap.png]`

**Recommendation:** Design a Server-Sent Events endpoint `GET /api/v1/experiments/{id}/stream` using FastAPI's `StreamingResponse`. Document the event schema. Update the frontend adapter to use `EventSource`. This is required for the RP live execution workflow validation.

---

### BUG-009

**ID:** BUG-009  
**Severity:** 🟠 HIGH  
**Area:** Architecture — API Security  
**Status:** Open  
**Source:** SEC-AUDIT-001 §3.1, SEC-007 (partial)  

**Title:** CORS configuration allows wildcard methods and headers — misconfiguration risk in deployed environments

**Steps to Reproduce:**
1. Open `services/api/src/quantlab_api/app.py`
2. Inspect `CORSMiddleware` configuration
3. Observe `allow_methods=["*"]` and `allow_headers=["*"]`

**Expected:** Explicit allowlists for HTTP methods and headers  
**Actual:** Wildcard allows any method and any header from allowed origins; if `QUANTLAB_CORS_ORIGINS` is ever widened, this becomes a CORS bypass vector

**Screenshot Placeholder:** `[BUG-009-cors-wildcard.png]`

**Recommendation:** Set `allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]` and `allow_headers=["Content-Type", "Authorization", "X-Request-ID", "X-API-Key"]`.

---

### BUG-010

**ID:** BUG-010  
**Severity:** 🟠 HIGH  
**Area:** CI — Coverage  
**Status:** Open  
**Source:** ARCH-AUDIT-001 §6, HIGH-003  

**Title:** API test coverage floor is 70% in `release.yml` vs 85–90% in `ci.yml` and `pyproject.toml`

**Steps to Reproduce:**
1. Open `.github/workflows/ci.yml` — locate `--cov-fail-under=85` (or 90 per RC2)
2. Open `.github/workflows/release.yml` — locate `--cov-fail-under=70`
3. Open `services/api/pyproject.toml` — locate `fail_under = 90`

**Expected:** Consistent coverage floor across all pipeline files  
**Actual:** A release can pass CI at 70% coverage while the coverage gate is set to 90% elsewhere; releases with insufficient coverage can be tagged

**Screenshot Placeholder:** `[BUG-010-coverage-inconsistency.png]`

**Recommendation:** Align all references to `--cov-fail-under=90`. Update `release.yml` gate job to match `pyproject.toml` and `ci.yml`.

---

### BUG-011

**ID:** BUG-011  
**Severity:** 🟠 HIGH  
**Area:** Studio UX — Architecture  
**Status:** Open  
**Source:** ARCH-AUDIT-001 §4.1, MEDIUM-002  

**Title:** `AppShell.tsx` bypasses adapter abstraction by directly importing mock notification service

**Steps to Reproduce:**
1. Open `apps/studio/src/components/shell/AppShell.tsx`
2. Search for `notificationService` import
3. Observe direct import from `@/lib/mock/services`

**Expected:** Notifications routed through `notificationsAdapter` per the established adapter abstraction pattern  
**Actual:** `notificationService.getAll()` is called directly from the mock services module, bypassing the adapter layer; switching `NEXT_PUBLIC_DATA_SOURCE=BACKEND` will not update notification data

**Screenshot Placeholder:** `[BUG-011-mock-bypass.png]`

**Recommendation:** Replace the direct mock import with a call through `notificationsAdapter.list()` (or equivalent). The backend adapter `notifications.ts` already exists.

---

### BUG-012

**ID:** BUG-012  
**Severity:** 🟠 HIGH  
**Area:** Accessibility — Focus Management  
**Status:** Open  
**Source:** A11Y-AUDIT-001 §2.2, A11Y-008  

**Title:** Focus is not managed after client-side route transitions — screen readers are not notified of page changes

**Steps to Reproduce:**
1. Open QuantLab Studio with a screen reader (VoiceOver/NVDA)
2. Navigate from `/experiments` to `/evidence`
3. Observe whether the screen reader announces the new page

**Expected:** Focus moves to `#main-content` after route transition; screen reader announces new page  
**Actual:** Focus remains on the navigation element that triggered the route change; screen reader does not announce the new page content

**Screenshot Placeholder:** `[BUG-012-focus-route-change.png]`

**Recommendation:** Implement `RouteAnnouncer` from `components/a11y/RouteAnnouncer.tsx` in `AppShell.tsx`. Programmatically focus `#main-content` (already has `tabIndex={-1}`) after each route change.

---

### BUG-013

**ID:** BUG-013  
**Severity:** 🟠 HIGH  
**Area:** API — Dashboard  
**Status:** Open  
**Source:** API-AUDIT-001 §3.3, API-004  

**Title:** Dashboard requires 5 concurrent API calls on every load — no consolidated summary endpoint

**Steps to Reproduce:**
1. Open QuantLab Studio Dashboard page
2. Open browser Network tab
3. Observe parallel requests to: `dashboard/stats`, `dashboard/research-progress`, `dashboard/validation-status`, `dashboard/evidence-summary`, `dashboard/knowledge-growth`

**Expected:** Dashboard data loadable via a single consolidated request, or individual requests with appropriate caching  
**Actual:** 5 concurrent HTTP requests fire simultaneously on every dashboard load (and on every window refocus with default TanStack Query settings)

**Screenshot Placeholder:** `[BUG-013-dashboard-5-requests.png]`

**Recommendation:** Implement `GET /api/v1/dashboard/summary` returning all widget data in one response. Set `staleTime: 30_000` on all dashboard TanStack Query hooks to prevent refetch on window focus.

---

### BUG-014

**ID:** BUG-014  
**Severity:** 🟠 HIGH  
**Area:** API — Evidence Explorer  
**Status:** Open  
**Source:** API-AUDIT-001 §3.4, API-005  

**Title:** Evidence Explorer aggregation endpoints (graph, timeline, stats) require DuckDB layer — no design exists

**Steps to Reproduce:**
1. Review `apps/studio/src/lib/api/adapters/types.ts` — `EvidenceExplorerAdapter`
2. Observe 15 methods including `getGraphData()`, `getTimeline()`, `getStats()`, `compare()`, `search()`
3. Review `packages/evidence-store/src` — evidence is stored as flat filesystem files

**Expected:** Efficient aggregation API backed by an indexed query layer  
**Actual:** The filesystem-based `EvidenceStore` would perform O(N) scans for every aggregation query; no DuckDB-backed index layer is designed

**Screenshot Placeholder:** `[BUG-014-evidence-explorer-design-gap.png]`

**Recommendation:** Design a DuckDB-backed aggregation layer for the evidence store before implementing Evidence Explorer endpoints. Establish a Beta limit of < 500 evidence files per research program.

---

### BUG-015

**ID:** BUG-015  
**Severity:** 🟠 HIGH  
**Area:** Docker — Infrastructure  
**Status:** Open  
**Source:** ARCH-AUDIT-001 §6, MEDIUM-004  

**Title:** Docker Compose maps `web` container to port 3000 but Studio runs on port 3001

**Steps to Reproduce:**
1. Open `infrastructure/docker-compose.yml`
2. Observe `web` service port mapping (3000:3000 or similar)
3. Review that `@quantlab/studio` Next.js server runs on port 3001

**Expected:** Studio container mapped to port 3001; or Studio service added as a separate Compose service  
**Actual:** Port mismatch means `docker-compose up` does not expose the Studio correctly; Studio is unreachable on the documented port

**Screenshot Placeholder:** `[BUG-015-docker-port-mismatch.png]`

**Recommendation:** Add a `studio` service to `docker-compose.yml` with port mapping `3001:3001`, or update the existing `web` service to reflect Studio's actual port.

---

## MEDIUM Issues

---

### BUG-016

**ID:** BUG-016  
**Severity:** 🟡 MEDIUM  
**Area:** API — Response Envelope  
**Status:** Open  
**Source:** API-AUDIT-001 §5, API-011  

**Title:** `/api/v1/health/ping` returns raw dict outside the `ApiResponse` envelope

**Steps to Reproduce:**
1. `GET /api/v1/health/ping`
2. Observe response: `{"ping": "pong"}`

**Expected:** Either documented as a deliberate exception, or wrapped in `ApiResponse` envelope  
**Actual:** All other endpoints use `ApiResponse<T>`; `ping` is undocumented exception to the contract

**Screenshot Placeholder:** `[BUG-016-ping-envelope.png]`

**Recommendation:** Document this exception explicitly in `docs/api-reference.md`. If a load balancer depends on this format, keep it — but document that consumers must not expect the `ApiResponse` envelope on this route.

---

### BUG-017

**ID:** BUG-017  
**Severity:** 🟡 MEDIUM  
**Area:** API — Version String  
**Status:** Open  
**Source:** API-AUDIT-001 §4, API-009  

**Title:** `ApiMeta.version` is hardcoded as `"0.1.0"` — does not reflect actual package version

**Steps to Reproduce:**
1. Call any API endpoint and inspect the `meta.version` field in the response
2. Compare with version in `services/api/pyproject.toml`

**Expected:** `meta.version` reflects the actual deployed API version  
**Actual:** Hardcoded `"0.1.0"` regardless of the package version

**Screenshot Placeholder:** `[BUG-017-version-hardcoded.png]`

**Recommendation:** Replace `default="0.1.0"` in `ApiMeta` with a dynamic reference to `quantlab_api.__version__` from `__init__.py`.

---

### BUG-018

**ID:** BUG-018  
**Severity:** 🟡 MEDIUM  
**Area:** Configuration — Environment  
**Status:** Open  
**Source:** SEC-AUDIT-001 §4.1, SEC-009 and SEC-010  

**Title:** `.env.example` missing Studio-specific env vars and lacks production safety annotations

**Steps to Reproduce:**
1. Open `quantlab/.env.example`
2. Search for `NEXT_PUBLIC_DATA_SOURCE` and `NEXT_PUBLIC_API_URL`
3. Search for production safety warnings on `QUANTLAB_DEBUG`

**Expected:** All environment variables documented; dangerous dev-only settings annotated  
**Actual:** Studio env vars absent from template; `QUANTLAB_DEBUG` has no "never set true in production" warning

**Screenshot Placeholder:** `[BUG-018-env-example-incomplete.png]`

**Recommendation:** Add `NEXT_PUBLIC_DATA_SOURCE=MOCK` and `NEXT_PUBLIC_API_URL=http://localhost:8000` to `.env.example`. Add `# ⚠️ NEVER set to true in production` comment on `QUANTLAB_DEBUG`.

---

### BUG-019

**ID:** BUG-019  
**Severity:** 🟡 MEDIUM  
**Area:** Architecture — Python Packaging  
**Status:** Open  
**Source:** ARCH-AUDIT-001 §4.3, LOW-002  

**Title:** `research-workspace` cross-package dependencies not declared in `pyproject.toml`

**Steps to Reproduce:**
1. Open `packages/research-workspace/pyproject.toml`
2. Inspect `[project.dependencies]`
3. Observe that `quantlab-experiment-engine`, `quantlab-evidence-store`, `quantlab-validation-engine`, `quantlab-knowledge-engine` are not listed

**Expected:** All runtime dependencies explicitly declared  
**Actual:** `research-workspace` imports from these packages without declaring them as dependencies; a standalone `pip install quantlab-research` would fail

**Screenshot Placeholder:** `[BUG-019-missing-deps.png]`

**Recommendation:** Add `quantlab-experiment-engine`, `quantlab-evidence-store`, `quantlab-validation-engine`, `quantlab-knowledge-engine`, and `quantlab-reporting` to `[project.dependencies]` in `research-workspace/pyproject.toml`.

---

### BUG-020

**ID:** BUG-020  
**Severity:** 🟡 MEDIUM  
**Area:** Documentation — Stale  
**Status:** Open  
**Source:** ARCH-AUDIT-001 §5.3, MEDIUM-003  

**Title:** Root README and architecture docs reference M003 Bootstrap state — severely outdated

**Steps to Reproduce:**
1. Open `quantlab/README.md` or `docs/architecture.md`
2. Observe milestone badge showing "M003 Bootstrap"
3. Observe architecture diagram showing `web/` as primary frontend (Studio is now primary)

**Expected:** Docs reflect RC2 state (v0.9.0-rc2), `studio/` as primary frontend, 12 API routers  
**Actual:** Docs describe the bootstrap state from many milestones ago; onboarding developers will be misled

**Screenshot Placeholder:** `[BUG-020-stale-docs.png]`

**Recommendation:** Update `README.md` milestone badge to RC2, update architecture diagram to show Studio as primary, update service port references to 3001.

---

### BUG-021

**ID:** BUG-021  
**Severity:** 🟡 MEDIUM  
**Area:** Accessibility — Icons  
**Status:** Open  
**Source:** A11Y-AUDIT-001 §2.1, A11Y-003  

**Title:** Icon-only interactive buttons lack `aria-label` attributes across shell components

**Steps to Reproduce:**
1. Open TopBar, NotificationsPanel, CommandPalette components in browser
2. Inspect all `<button>` elements containing only Phosphor icon SVGs
3. Check for `aria-label` or visually-hidden text

**Expected:** All icon-only buttons have a descriptive `aria-label`  
**Actual:** Multiple buttons identified as lacking accessible labels; screen readers announce "button" with no context

**Screenshot Placeholder:** `[BUG-021-icon-labels.png]`

**Recommendation:** Audit all `<button>` elements in `TopBar.tsx`, `NotificationsPanel.tsx`, `CommandPalette.tsx`, and `Sidebar.tsx` for icon-only instances. Add `aria-label="[action description]"` to each.

---

### BUG-022

**ID:** BUG-022  
**Severity:** 🟡 MEDIUM  
**Area:** Accessibility — Landmarks  
**Status:** Open  
**Source:** A11Y-AUDIT-001 §4, A11Y-018  

**Title:** `TopBar` component missing `role="banner"` landmark — screen reader navigation incomplete

**Steps to Reproduce:**
1. Open QuantLab Studio with a screen reader
2. Invoke landmark navigation (e.g., VoiceOver Rotor → Landmarks)
3. Observe available landmarks

**Expected:** TopBar/header identified as `banner` landmark  
**Actual:** `<nav>` (Sidebar) and `<main>` are present; TopBar has no landmark designation, fragmenting screen reader navigation

**Screenshot Placeholder:** `[BUG-022-topbar-landmark.png]`

**Recommendation:** Add `role="banner"` to the outermost element of `TopBar.tsx`, or wrap in a `<header>` element.

---

### BUG-023

**ID:** BUG-023  
**Severity:** 🟡 MEDIUM  
**Area:** API — Snake to camelCase  
**Status:** Open  
**Source:** API-AUDIT-001 §6, API-013  

**Title:** Snake_case to camelCase translation is manual in every backend adapter — prone to drift

**Steps to Reproduce:**
1. Review any backend adapter file (e.g., `apps/studio/src/lib/api/adapters/backend/experiments.ts`)
2. Observe manual field mapping: `page_size → pageSize`, `has_more → hasMore`
3. Identify that renaming any Python response field requires updating each adapter independently

**Expected:** Centralised camelCase transformation utility or middleware  
**Actual:** Manual field-by-field mapping in each adapter; any Python field rename is a multi-file change with high drift risk

**Screenshot Placeholder:** `[BUG-023-manual-casing.png]`

**Recommendation:** Implement a `toCamelCase(obj)` utility function in `apps/studio/src/lib/api/utils.ts` and use it in all backend adapters, or configure Pydantic to emit camelCase via `model_config = ConfigDict(populate_by_name=True)` and `alias_generator=camelize`.

---

### BUG-024

**ID:** BUG-024  
**Severity:** 🟡 MEDIUM  
**Area:** Docker — Config  
**Status:** Open  
**Source:** SEC-AUDIT-001 §4.3, SEC-012  

**Title:** `docker-compose.yml` inlines environment variables without Docker secrets mechanism

**Steps to Reproduce:**
1. Open `infrastructure/docker-compose.yml`
2. Observe `environment:` block with inline `QUANTLAB_ENVIRONMENT=development`
3. Note no `env_file:` directive or Docker secrets references

**Expected:** Non-secret config via `env_file:`; secrets via Docker secrets or `.env` file  
**Actual:** All config is inlined in the Compose file; any secret added here would be committed to version control

**Screenshot Placeholder:** `[BUG-024-docker-inline-env.png]`

**Recommendation:** Add `env_file: ../.env` directive to the API service in `docker-compose.yml`. Document which variables are required in `.env.example`.

---

### BUG-025

**ID:** BUG-025  
**Severity:** 🟡 MEDIUM  
**Area:** Studio — Performance  
**Status:** Open  
**Source:** PERF-AUDIT-001 §3.1, PERF-004  

**Title:** Recharts imported statically on all routes — inflates non-dashboard page bundles

**Steps to Reproduce:**
1. Build the Studio: `cd quantlab/apps/studio && pnpm build`
2. Inspect bundle analysis output
3. Observe Recharts (~60 KB gzipped) in routes that do not render charts

**Expected:** Recharts lazy-loaded only on routes that render charts  
**Actual:** Static import causes Recharts to be included in the primary bundle for all routes

**Screenshot Placeholder:** `[BUG-025-recharts-bundle.png]`

**Recommendation:** Wrap chart components in `next/dynamic({ ssr: false })` on non-dashboard routes. Already listed in `next.config.ts` `optimizePackageImports` but dynamic import still needed for code-split at route level.

---

### BUG-026

**ID:** BUG-026  
**Severity:** 🟡 MEDIUM  
**Area:** Studio — Performance  
**Status:** Open  
**Source:** PERF-AUDIT-001 §3.4  

**Title:** TanStack Query dashboard hooks use default `staleTime` — triggers up to 5 simultaneous refetches on window focus

**Steps to Reproduce:**
1. Open QuantLab Studio Dashboard
2. Switch to another application, then switch back
3. Observe Network tab — all 5 dashboard endpoints refetch simultaneously

**Expected:** Dashboard data cached for 30 seconds; no refetch on window focus for chart data  
**Actual:** Every window focus event triggers 5 parallel API calls

**Screenshot Placeholder:** `[BUG-026-tanstack-refetch.png]`

**Recommendation:** Set `staleTime: 30_000` and `refetchOnWindowFocus: false` on all dashboard `useQuery` hooks.

---

### BUG-027

**ID:** BUG-027  
**Severity:** 🟡 MEDIUM  
**Area:** Python — Dependency Versions  
**Status:** Open  
**Source:** SEC-AUDIT-001 §6.3, SEC-018  

**Title:** Python packages use unbounded `>=` version ranges — breaking major version upgrades consumed automatically

**Steps to Reproduce:**
1. Open `services/api/pyproject.toml`
2. Observe `fastapi>=0.115.0`, `pydantic>=2.10.0`, etc.
3. Consider: FastAPI 1.0 (hypothetical breaking change) would be auto-resolved by pip

**Expected:** Compatible-release specifiers (`~=`) to allow patch updates but not minor/major surprises  
**Actual:** Unbounded lower bounds; a new major version of any dependency could break the API without warning

**Screenshot Placeholder:** `[BUG-027-version-ranges.png]`

**Recommendation:** Change to `fastapi~=0.115.0`, `pydantic~=2.10.0`, `uvicorn~=0.32.0`, `duckdb~=1.1.3`, `polars~=1.18.0` in `services/api/pyproject.toml`.

---

## LOW Issues

---

### BUG-028

**ID:** BUG-028  
**Severity:** 🟢 LOW  
**Area:** Architecture — Empty Directory  
**Status:** Open  
**Source:** ARCH-AUDIT-001 §5.2, LOW-003  

**Title:** `components/charts/` directory exists but is empty — dead code directory

**Steps to Reproduce:**
1. List `apps/studio/src/components/charts/`
2. Observe empty directory

**Expected:** Directory either contains components or does not exist  
**Actual:** Empty directory confuses developers about where chart components live  

**Recommendation:** Remove the empty `components/charts/` directory.

---

### BUG-029

**ID:** BUG-029  
**Severity:** 🟢 LOW  
**Area:** Architecture — Component Duplication  
**Status:** Open  
**Source:** ARCH-AUDIT-001 §5.2, LOW-004  

**Title:** `Button`, `Card`, `Badge` components duplicated between `packages/ui/` and `apps/studio/src/components/design-system/`

**Steps to Reproduce:**
1. List `packages/ui/src/components/`
2. List `apps/studio/src/components/design-system/`
3. Observe overlapping component names

**Expected:** Clear ownership: `packages/ui` provides cross-app primitives; Studio extends them  
**Actual:** Both packages define primitives independently; Studio design-system has richer variants but the relationship is undocumented  

**Recommendation:** Document formal ownership policy: `packages/ui` are cross-app primitives; Studio design-system components extend them. Prevent future duplication by exporting from `packages/ui` only.

---

### BUG-030

**ID:** BUG-030  
**Severity:** 🟢 LOW  
**Area:** Security — Error Details  
**Status:** Open  
**Source:** SEC-AUDIT-001 §2.2, SEC-005  

**Title:** `errorFromResponse()` stores full HTTP response body in error `details` — potential sensitive data exposure in error boundaries

**Steps to Reproduce:**
1. Review `apps/studio/src/lib/api/client.ts` — `errorFromResponse()`
2. Observe: `details = typeof json === "object" && json !== null ? json : { raw: json }`
3. Consider a backend inadvertently including sensitive data in a 4xx response body

**Expected:** `details` filtered to a safe allowlist of fields  
**Actual:** Full response body stored; if backend sends sensitive data in an error response, it appears in the error object and potentially in `ApiErrorBoundary` UI output  

**Recommendation:** Define and enforce an allowlist for the `details` object (e.g., `{ code, message, fields }` only).

---

### BUG-031

**ID:** BUG-031  
**Severity:** 🟢 LOW  
**Area:** Accessibility — Focus Ring  
**Status:** Open  
**Source:** A11Y-AUDIT-001 §2.2, A11Y-011  

**Title:** Some components may suppress focus ring via `focus:outline-none` without providing alternative

**Steps to Reproduce:**
1. Search codebase for `focus:outline-none` in TSX/CSS files
2. For each match, verify that an alternative focus indicator is provided

**Expected:** No `focus:outline-none` without a replacement focus indicator  
**Actual:** Potential for hidden focus on interactive elements — full audit required  

**Recommendation:** Run `grep -r "focus:outline-none" apps/studio/src/` and review each occurrence. Replace with `focus-visible:outline-none focus-visible:ring-2` pattern if suppression is needed.

---

### BUG-032

**ID:** BUG-032  
**Severity:** 🟢 LOW  
**Area:** Accessibility — Charts  
**Status:** Open  
**Source:** A11Y-AUDIT-001 §2.4, A11Y-016  

**Title:** Dashboard chart components (Recharts SVG) lack `role="img"` and `aria-label` — invisible to screen readers

**Steps to Reproduce:**
1. Open QuantLab Studio Dashboard with a screen reader
2. Navigate to chart components
3. Observe what the screen reader announces

**Expected:** Charts announced as images with descriptive labels; data table alternative available  
**Actual:** SVG charts rendered without semantic roles; screen readers either skip or read SVG internals  

**Recommendation:** Wrap all Recharts instances in the `ChartContainer` component from `components/a11y/ChartContainer.tsx`. Add descriptive `aria-label` to each chart wrapper.

---

### BUG-033

**ID:** BUG-033  
**Severity:** 🟢 LOW  
**Area:** Performance — Backend  
**Status:** Open  
**Source:** PERF-AUDIT-001 §2.1, PERF-001  

**Title:** `duckdb` and `polars` imported as runtime dependencies in `quantlab-api` but not used in any endpoint

**Steps to Reproduce:**
1. Open `services/api/pyproject.toml` — observe `duckdb` and `polars` in `[project.dependencies]`
2. Search source files for `import duckdb` or `import polars`
3. Observe no active usage

**Expected:** Unused heavy C-extension libraries declared as optional until actively used  
**Actual:** `duckdb` and `polars` inflate the container image and import time without benefit  

**Recommendation:** Move `duckdb` and `polars` to `[project.optional-dependencies.data]` until the domain endpoints are wired.

---

### BUG-034

**ID:** BUG-034  
**Severity:** 🟢 LOW  
**Area:** Documentation — Roadmap  
**Status:** Open  
**Source:** ARCH-AUDIT-001 §6, LOW-005  

**Title:** `Roadmap.md` shows Phase 0/1/2 as "Not Started" — reflects initial bootstrap state, not RC2 reality

**Steps to Reproduce:**
1. Open `02_Product/Roadmap.md`
2. Observe phase status fields

**Expected:** Roadmap updated to reflect actual milestone completion through RC2  
**Actual:** Phase statuses are stale; onboarding readers believe no work has been done  

**Recommendation:** Update `Roadmap.md` to mark completed milestones (M001–M013) as complete. Reflect RC2 as the current state.

---

## Issue Classification Matrix

| ID | Title (Short) | Severity | Area | Beta Blocker |
|----|--------------|----------|------|-------------|
| BUG-001 | Domain API endpoints all 501 | 🔴 CRITICAL | API Backend | **YES** |
| BUG-002 | Skip navigation missing | 🔴 CRITICAL | Accessibility | **YES** |
| BUG-003 | Framer Motion ignores reduced-motion | 🔴 CRITICAL | Accessibility | **YES** |
| BUG-004 | No `pip-audit` in CI | 🔴 CRITICAL | Security | **YES** |
| BUG-005 | No `pnpm audit` in CI | 🔴 CRITICAL | Security | **YES** |
| BUG-006 | Python 3.12 vs 3.13 target mismatch | 🔴 CRITICAL | Architecture | **YES** |
| BUG-007 | `/experiments/recent` route conflict | 🟠 HIGH | API Routing | Yes |
| BUG-008 | Live execution needs SSE/WebSocket | 🟠 HIGH | API Design | Yes |
| BUG-009 | CORS wildcard methods/headers | 🟠 HIGH | Security | Yes |
| BUG-010 | Coverage floor inconsistency (70/90%) | 🟠 HIGH | CI/CD | Yes |
| BUG-011 | AppShell bypasses adapter pattern | 🟠 HIGH | Architecture | No |
| BUG-012 | Focus not managed on route change | 🟠 HIGH | Accessibility | Yes |
| BUG-013 | 5 concurrent dashboard API calls | 🟠 HIGH | Performance | No |
| BUG-014 | Evidence Explorer needs DuckDB layer | 🟠 HIGH | Architecture | No |
| BUG-015 | Docker port mismatch (3000 vs 3001) | 🟠 HIGH | Infrastructure | No |
| BUG-016 | `ping` endpoint bypasses envelope | 🟡 MEDIUM | API Contract | No |
| BUG-017 | `ApiMeta.version` hardcoded | 🟡 MEDIUM | API | No |
| BUG-018 | `.env.example` incomplete | 🟡 MEDIUM | Config | No |
| BUG-019 | `research-workspace` deps undeclared | 🟡 MEDIUM | Packaging | No |
| BUG-020 | README/docs stale (M003 era) | 🟡 MEDIUM | Documentation | No |
| BUG-021 | Icon buttons missing `aria-label` | 🟡 MEDIUM | Accessibility | No |
| BUG-022 | TopBar missing `role="banner"` | 🟡 MEDIUM | Accessibility | No |
| BUG-023 | Manual snake→camelCase per adapter | 🟡 MEDIUM | API | No |
| BUG-024 | Docker Compose inlines env vars | 🟡 MEDIUM | Security | No |
| BUG-025 | Recharts static import inflates bundle | 🟡 MEDIUM | Performance | No |
| BUG-026 | Dashboard hooks use default staleTime | 🟡 MEDIUM | Performance | No |
| BUG-027 | Unbounded Python dep version ranges | 🟡 MEDIUM | Security | No |
| BUG-028 | Empty `components/charts/` directory | 🟢 LOW | Architecture | No |
| BUG-029 | Component duplication ui vs design-sys | 🟢 LOW | Architecture | No |
| BUG-030 | Full error body stored in details | 🟢 LOW | Security | No |
| BUG-031 | `focus:outline-none` unsuppressed | 🟢 LOW | Accessibility | No |
| BUG-032 | Charts lack `role="img"` + `aria-label` | 🟢 LOW | Accessibility | No |
| BUG-033 | DuckDB/Polars unused in API package | 🟢 LOW | Performance | No |
| BUG-034 | Roadmap.md shows stale phase statuses | 🟢 LOW | Documentation | No |

---

*Generated: 2026-08-29 | QuantLab M014 Internal Beta Validation Program | Principal QA Engineer*

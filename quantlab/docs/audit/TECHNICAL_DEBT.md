# Technical Debt Register — QuantLab

**Document:** DEBT-REGISTER-001  
**Milestone:** M013 – System Architecture & Release Readiness Audit  
**Date:** 2026-08  
**Status:** Active  
**Review Cadence:** Monthly  

---

## Purpose

This register tracks all identified technical debt items in the QuantLab codebase. Each item is assessed for severity, impact, and estimated effort. Items are prioritised for resolution in upcoming milestones.

---

## Debt Items

### DEBT-001

| Field | Value |
|-------|-------|
| **ID** | DEBT-001 |
| **Severity** | 🔴 Critical |
| **Component** | `services/api` — `pyproject.toml` |
| **Description** | `quantlab-api` declares `requires-python = ">=3.12"` and uses `py312` targets in Ruff, Black, and MyPy, while all domain packages require Python ≥3.13. The service will be importable on 3.12 even though all its domain dependencies require 3.13. |
| **Impact** | Latent runtime breakage if deployed on Python 3.12. Misleads developers into thinking the API is 3.12-compatible. |
| **Recommendation** | Change `requires-python = ">=3.13"`, update `ruff.target-version = "py313"`, `black.target-version = ["py313"]`, `mypy.python_version = "3.13"` in `services/api/pyproject.toml`. |
| **Priority** | P0 — Fix before Beta |
| **Estimated Effort** | 15 minutes |

---

### DEBT-002

| Field | Value |
|-------|-------|
| **ID** | DEBT-002 |
| **Severity** | 🔴 Critical |
| **Component** | CI/CD — `release.yml` |
| **Description** | The release workflow uses `--cov-fail-under=70` for the backend API tests, while `ci.yml` uses `--cov-fail-under=85` and `pyproject.toml` sets `fail_under = 85`. A release can pass CI with 70% coverage despite the stated 85% threshold. |
| **Impact** | Releases can be cut with lower quality than the engineering standard dictates. Coverage regressions will go undetected at release time. |
| **Recommendation** | Update `release.yml` gate job to `--cov-fail-under=85`. |
| **Priority** | P0 — Fix before Beta |
| **Estimated Effort** | 5 minutes |

---

### DEBT-003

| Field | Value |
|-------|-------|
| **ID** | DEBT-003 |
| **Severity** | 🔴 Critical |
| **Component** | `services/api` — All domain endpoints |
| **Description** | Backend adapters in `adapters/backend/` reference ~20 domain endpoints that do not exist in the Python API. When `NEXT_PUBLIC_DATA_SOURCE=BACKEND`, all Studio pages except health-related features produce network errors. |
| **Impact** | BACKEND mode is completely non-functional for all domain data. Any stakeholder demo with a live backend will fail. |
| **Recommendation** | Add FastAPI routers with `501 Not Implemented` stubs for all planned endpoints so the Studio can switch to BACKEND mode without crashes. |
| **Priority** | P0 — Fix before Beta |
| **Estimated Effort** | 4 hours |

---

### DEBT-004

| Field | Value |
|-------|-------|
| **ID** | DEBT-004 |
| **Severity** | 🟠 High |
| **Component** | `apps/studio/src/components/shell/AppShell.tsx` |
| **Description** | `AppShell` imports `notificationService` directly from `@/lib/mock/services`, bypassing the adapter abstraction layer that all other domains use. |
| **Impact** | Notifications will always use mock data even when `NEXT_PUBLIC_DATA_SOURCE=BACKEND`. Any notification-related feature cannot be backed by real data without modifying the component. Violates the integration layer contract. |
| **Recommendation** | Import `notificationsAdapter` from `@/lib/api/adapters` and route through it. |
| **Priority** | P1 — Fix before Beta |
| **Estimated Effort** | 1 hour |

---

### DEBT-005

| Field | Value |
|-------|-------|
| **ID** | DEBT-005 |
| **Severity** | 🟠 High |
| **Component** | `apps/studio` — CI |
| **Description** | No frontend coverage floor is enforced in CI. `vitest.config.ts` has no `coverageThreshold`. The CI collects coverage but does not fail on low percentages. |
| **Impact** | Frontend coverage can regress to 0% without CI blocking. Quality standard is documented (≥75%) but not enforced. |
| **Recommendation** | Add `thresholds: { lines: 75 }` to `vitest.config.ts` coverage config. Update CI to fail if coverage drops below 75%. |
| **Priority** | P1 — Fix before Beta |
| **Estimated Effort** | 30 minutes |

---

### DEBT-006

| Field | Value |
|-------|-------|
| **ID** | DEBT-006 |
| **Severity** | 🟠 High |
| **Component** | All — Security |
| **Description** | No dependency vulnerability scanning exists in CI for either Python (`pip-audit`) or Node.js (`pnpm audit`). Known CVEs in transitive dependencies will go undetected. |
| **Impact** | A CVE in `fastapi`, `pydantic`, `recharts`, or `framer-motion` could remain undetected indefinitely. Unacceptable for Beta. |
| **Recommendation** | Add `pip-audit` step to `test-backend` CI job and `pnpm audit --audit-level=high` to `lint-frontend` CI job. |
| **Priority** | P1 — Fix before Beta |
| **Estimated Effort** | 2 hours |

---

### DEBT-007

| Field | Value |
|-------|-------|
| **ID** | DEBT-007 |
| **Severity** | 🟠 High |
| **Component** | `services/api` — Security |
| **Description** | No HTTP security headers are set (`X-Content-Type-Options`, `X-Frame-Options`, `Content-Security-Policy`). No authentication exists on any endpoint. CORS allows all methods and headers. |
| **Impact** | Any actor with network access can call the API without credentials. Standard browser security protections are absent. |
| **Recommendation** | Add `SecurityHeadersMiddleware`. Implement API key authentication. Restrict CORS to explicit method/header lists. |
| **Priority** | P1 — Fix before Beta |
| **Estimated Effort** | 1 day |

---

### DEBT-008

| Field | Value |
|-------|-------|
| **ID** | DEBT-008 |
| **Severity** | 🟡 Medium |
| **Component** | `packages/kernel` |
| **Description** | The `kernel` package imports as `import kernel`, not `import quantlab_kernel`. The package name is `quantlab-kernel` but the module name is `kernel`, creating potential namespace collisions with any other `kernel` package in the Python ecosystem. |
| **Impact** | If another package named `kernel` is installed, imports will break silently or raise `ImportError`. Naming is inconsistent with all other `quantlab_*` packages. |
| **Recommendation** | Rename `packages/kernel/src/kernel/` to `packages/kernel/src/quantlab_kernel/`. Update all imports across the codebase (`from kernel.events` → `from quantlab_kernel.events`). Update `pyproject.toml` accordingly. |
| **Priority** | P2 — Fix post-Beta |
| **Estimated Effort** | 4 hours (broad import changes) |

---

### DEBT-009

| Field | Value |
|-------|-------|
| **ID** | DEBT-009 |
| **Severity** | 🟡 Medium |
| **Component** | `apps/studio/src/components/shell/AppShell.tsx` — Accessibility |
| **Description** | No skip navigation link exists. Users navigating by keyboard must tab through the entire sidebar on every page. `lang="en"` is missing from `<html>`. Framer Motion page transitions do not respect `prefers-reduced-motion`. ARIA landmark regions (`role="banner"`, `aria-label` on nav) are absent. |
| **Impact** | Fails WCAG 2.1 AA criteria 2.4.1, 3.1.1, and 1.4.12. Inaccessible to keyboard-only and screen reader users. |
| **Recommendation** | Add skip link, `lang="en"`, `useReducedMotion()` hook, and ARIA landmarks in a single focused accessibility pass. |
| **Priority** | P1 — Fix before Beta |
| **Estimated Effort** | 4 hours |

---

### DEBT-010

| Field | Value |
|-------|-------|
| **ID** | DEBT-010 |
| **Severity** | 🟡 Medium |
| **Component** | `packages/research-workspace/pyproject.toml` |
| **Description** | `research-workspace` imports from `quantlab_experiments`, `quantlab_evidence`, `quantlab_validation`, and `quantlab_knowledge` at runtime, but none of these are declared in `[project.dependencies]`. The package relies on them being pre-installed in the shared venv. |
| **Impact** | A standalone `pip install quantlab-research-workspace` would succeed but `import quantlab_research` would fail with `ModuleNotFoundError`. |
| **Recommendation** | Add all runtime dependencies to `[project.dependencies]` in `research-workspace/pyproject.toml`. |
| **Priority** | P2 — Fix post-Beta |
| **Estimated Effort** | 30 minutes |

---

### DEBT-011

| Field | Value |
|-------|-------|
| **ID** | DEBT-011 |
| **Severity** | 🟡 Medium |
| **Component** | `services/api/src/quantlab_api/models/common.py` |
| **Description** | `ApiMeta.version` is hardcoded as `Field(default="0.1.0")`. When the API version is incremented, this string must be updated separately from `pyproject.toml` and `__version__`. |
| **Impact** | Version skew between `pyproject.toml`, `__version__`, and response envelopes. Clients relying on `meta.version` will see stale versions. |
| **Recommendation** | Import `__version__` from `quantlab_api` and use `Field(default_factory=lambda: __version__)`. |
| **Priority** | P2 — Fix post-Beta |
| **Estimated Effort** | 15 minutes |

---

### DEBT-012

| Field | Value |
|-------|-------|
| **ID** | DEBT-012 |
| **Severity** | 🟡 Medium |
| **Component** | `infrastructure/docker-compose.yml` |
| **Description** | Docker Compose only defines `web` (port 3000) and `api` services. The Studio app (`apps/studio`) on port 3001 has no Compose service definition. `QUANTLAB_CORS_ORIGINS` in Compose only allows port 3000. |
| **Impact** | Developers using Docker cannot run the Studio (the primary research UI) via Compose. The web app is a landing page stub with no real content. |
| **Recommendation** | Add a `studio` service definition to `docker-compose.yml` or update the `web` service to serve the Studio. |
| **Priority** | P2 — Fix post-Beta |
| **Estimated Effort** | 2 hours |

---

### DEBT-013

| Field | Value |
|-------|-------|
| **ID** | DEBT-013 |
| **Severity** | 🟡 Medium |
| **Component** | `apps/studio` — Performance |
| **Description** | `recharts` (~60 KB gzipped), `framer-motion` (~40 KB), and heavy Radix UI primitives are statically imported. No dynamic imports or code splitting are used for chart-heavy routes. |
| **Impact** | First-load JS bundle may exceed the 350 KB target. Users on slow connections experience longer Time-to-Interactive. |
| **Recommendation** | Use `next/dynamic` with `ssr: false` for `RelationshipGraph`, `KnowledgeGraph`, and chart components not visible above the fold. |
| **Priority** | P2 — Fix post-Beta |
| **Estimated Effort** | 4 hours |

---

### DEBT-014

| Field | Value |
|-------|-------|
| **ID** | DEBT-014 |
| **Severity** | 🟢 Low |
| **Component** | `packages/evidence-store` |
| **Description** | `EvidenceStore` performs O(N) filesystem scans for `list()`, `search()`, and summary operations. There is no in-memory index or DuckDB-backed query layer. |
| **Impact** | For Beta with < 500 evidence files: acceptable. For production with 10,000+ files: search latency will degrade to seconds. |
| **Recommendation** | Add a DuckDB-backed metadata index to `EvidenceStore`. Index is populated on load and updated on write. |
| **Priority** | P3 — Plan for M015 |
| **Estimated Effort** | 3 days |

---

### DEBT-015

| Field | Value |
|-------|-------|
| **ID** | DEBT-015 |
| **Severity** | 🟢 Low |
| **Component** | `packages/kernel/src/kernel/events` |
| **Description** | `EventDispatcher` dispatches events synchronously, blocking the calling thread. With > 10 subscribers or expensive subscriber logic, this degrades caller throughput. |
| **Impact** | For Beta with small scale: acceptable. For production bulk operations (evidence ingestion loop, experiment batch runs): potential bottleneck. |
| **Recommendation** | Add optional async dispatch mode using `asyncio` or `ThreadPoolExecutor`. |
| **Priority** | P3 — Plan for M015 |
| **Estimated Effort** | 2 days |

---

### DEBT-016

| Field | Value |
|-------|-------|
| **ID** | DEBT-016 |
| **Severity** | 🟢 Low |
| **Component** | `apps/studio/src/lib/api/adapters/types.ts` |
| **Description** | `ResearchAdapter` is a monolithic interface with 30+ methods, making it tightly coupled and difficult to evolve independently. |
| **Impact** | Adding or changing one method signature requires updating all `ResearchAdapter` implementations. High cognitive overhead for new contributors. |
| **Recommendation** | Decompose into `HypothesisAdapter`, `ExecutionAdapter`, `QualificationAdapter`, `EvidenceReviewAdapter`, `ReportAdapter`. |
| **Priority** | P3 — Plan for M013/M014 |
| **Estimated Effort** | 4 hours |

---

### DEBT-017

| Field | Value |
|-------|-------|
| **ID** | DEBT-017 |
| **Severity** | 🟢 Low |
| **Component** | `apps/studio` — Roadmap |
| **Description** | The `Roadmap.md` at `02_Product/Roadmap.md` describes Phase 0 as "In Progress" and all subsequent phases as "Not Started", which does not reflect the RC1 reality where Phases 0–3 are substantially complete. |
| **Impact** | Misrepresents project state to stakeholders. New contributors may implement work that was already done. |
| **Recommendation** | Update Roadmap to reflect actual milestone completion. Replace phased model with current milestone-based tracking. |
| **Priority** | P3 — Administrative |
| **Estimated Effort** | 2 hours |

---

### DEBT-018

| Field | Value |
|-------|-------|
| **ID** | DEBT-018 |
| **Severity** | 🟢 Low |
| **Component** | `apps/studio` — `components/charts/` |
| **Description** | `components/charts/` directory is empty. Dead code creates confusion about intended structure. |
| **Impact** | Minor: causes confusion in code navigation. |
| **Recommendation** | Remove the directory or add a `README.md` explaining its intended future use. |
| **Priority** | P4 — Housekeeping |
| **Estimated Effort** | 5 minutes |

---

## Debt Summary by Severity

| Severity | Count | IDs |
|----------|-------|-----|
| 🔴 Critical | 3 | DEBT-001, DEBT-002, DEBT-003 |
| 🟠 High | 4 | DEBT-004, DEBT-005, DEBT-006, DEBT-007 |
| 🟡 Medium | 6 | DEBT-008, DEBT-009, DEBT-010, DEBT-011, DEBT-012, DEBT-013 |
| 🟢 Low | 5 | DEBT-014, DEBT-015, DEBT-016, DEBT-017, DEBT-018 |

## Priority Resolution Schedule

| Priority | Target Milestone | Items |
|----------|-----------------|-------|
| P0 (Beta Blocking) | M013 | DEBT-001, DEBT-002, DEBT-003 |
| P1 (Beta Recommended) | M013 | DEBT-004, DEBT-005, DEBT-006, DEBT-007, DEBT-009 |
| P2 (Post-Beta) | M014 | DEBT-008, DEBT-010, DEBT-011, DEBT-012, DEBT-013 |
| P3 (Roadmap) | M015 | DEBT-014, DEBT-015, DEBT-016, DEBT-017 |
| P4 (Housekeeping) | Any PR | DEBT-018 |

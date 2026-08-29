# Architecture Review — QuantLab RC1 → Beta

**Document:** ARCH-AUDIT-001  
**Milestone:** M013 – System Architecture & Release Readiness Audit  
**Auditor:** Principal Software Architect  
**Date:** 2026-08  
**Status:** Final  

---

## 1. Executive Summary

QuantLab's monorepo architecture is fundamentally sound. The layered Python pipeline (kernel → domain packages → orchestrator), the FastAPI gateway, and the Next.js Studio frontend with a three-layer API abstraction are all coherently designed and correctly separated. The platform is **conditionally ready for Beta** with seven critical and high-priority items that must be resolved before a public Beta release.

---

## 2. Package Boundary Analysis

### 2.1 Python Package Graph

```
kernel (foundation — no quantlab deps)
  ├── data-loader          (CSV ingestion)
  ├── features             (Technical indicators — SMA)
  ├── reporting            (Markdown report generation)
  ├── dataset-qualification (Data suitability checks)
  ├── experiment-engine    (Experiment lifecycle)
  ├── evidence-store       (Immutable filesystem repository)
  ├── knowledge-engine     (Institutional knowledge + confidence)
  ├── validation-engine    (depends on experiment-engine + evidence-store)
  └── research-workspace   (top-level orchestrator — depends on all above)
```

**Finding:** No circular dependencies detected. Install order is deterministic and documented. Dependency arrows flow in one direction only. ✅

### 2.2 TypeScript Package Graph

```
@quantlab/types    (shared TS types — no runtime deps)
@quantlab/ui       (shared React components — depends on types)
@quantlab/studio   (Research Workbench — depends on ui + types)
@quantlab/web      (Landing page — depends on ui + types)
```

**Finding:** Workspace boundaries are clean. Studio correctly imports from `@/lib/api` barrel only and never from adapter subpaths. ✅

### 2.3 Package Version Matrix Inconsistency

| Package | Version | Requires Python |
|---------|---------|-----------------|
| All Python domain packages | 1.0.0 / 0.1.0 | ≥3.13 |
| `quantlab-api` | 0.1.0 | ≥**3.12** ← inconsistency |

**Finding [CRITICAL-001]:** `quantlab-api` declares `requires-python = ">=3.12"` while every domain package targets `>=3.13`. The `pyproject.toml` tooling (`ruff.target-version`, `black.target-version`, `mypy.python_version`) is also set to `py312`/`3.12`. This creates a latent risk: Python 3.12 users could install the API but fail on 3.13-syntax dependencies.

---

## 3. Public API Stability

### 3.1 Python Package APIs

All domain packages expose `__all__` in `__init__.py`. Consumers are restricted to the package root. Internal module paths (e.g., `quantlab_evidence.store`) are private.

**Finding:** Public API surface is well-controlled and explicitly enumerated. ✅

**Finding [MEDIUM-001]:** `quantlab-kernel` exports `kernel.*` (not `quantlab_kernel.*`). The package name registered with pip is `quantlab-kernel`, but the importable module is `kernel`. This is a naming mismatch that will break if any other `kernel` package is installed, and makes `import kernel` ambiguous at the project level.

### 3.2 TypeScript Adapter Contracts

The `adapters/types.ts` file defines interfaces that both mock and backend adapters implement. This is the correct pattern.

**Finding [HIGH-001]:** The `ResearchAdapter` interface (145+ methods) is significantly larger than the other adapter interfaces. It has no grouping or sub-interface composition. If any method signature changes, all adapter implementations and all tests must be updated simultaneously. This creates high coupling.

**Finding [HIGH-002]:** Backend adapter stubs (e.g., `experimentsBackendAdapter`) call `/api/v1/experiments` which does not exist in the Python backend. The backend only implements `/api/v1/health*`. There is no guard, stub response, or documented placeholder behaviour for backend mode in the current API — switching `NEXT_PUBLIC_DATA_SOURCE=BACKEND` results in network errors for all non-health endpoints.

---

## 4. Layering & Domain Ownership

### 4.1 Frontend Layering

```
Page → TanStack Query hook → Domain fn → Adapter → (Mock | HTTP)
```

The Studio enforces strict layering. No component accesses mock services or adapters directly. ✅

**Finding [MEDIUM-002]:** `AppShell.tsx` directly imports `notificationService` from `@/lib/mock/services`:
```typescript
import { notificationService } from "@/lib/mock/services";
// ...
notificationService.getAll().then(setNotifications);
```
This violates the adapter abstraction established for all other domains. Notifications should route through the `NotificationsAdapter`.

### 4.2 Backend Layering

The FastAPI app has: Middleware → Router → Model. There is no service layer yet because only health endpoints exist.

**Finding [LOW-001]:** `ApiResponse.fail()` returns `ApiResponse[None]` typed, but the `error.details` field is typed `dict[str, object] | None`. In `validation_exception_handler`, this is set via `envelope.error.details = {"fields": field_errors}` with a `type: ignore` comment. This is a type safety escape hatch that should be resolved with a proper `ValidationErrorDetail` model.

### 4.3 Research Workspace Orchestration

`ResearchWorkspace` correctly delegates to domain packages without reimplementing logic.

**Finding [LOW-002]:** `research-workspace` imports directly from `quantlab_experiments`, `quantlab_evidence`, `quantlab_validation`, and `quantlab_knowledge`, bypassing only the `kernel`. This is correct but none of these inter-package dependencies are declared in `research-workspace/pyproject.toml`. The package relies on them being pre-installed, which works in the shared-venv CI model but would fail on a standalone install.

---

## 5. Folder Structure

### 5.1 Monorepo Root

Clean separation: `apps/`, `packages/`, `services/`, `research-programs/`, `docs/`, `infrastructure/`, `scripts/`. ✅

### 5.2 Studio Component Structure

```
components/
  shell/          ← AppShell, Sidebar, TopBar, CommandPalette
  design-system/  ← Button, Card, Badge, MetricCard, …
  dashboard/      ← Dashboard-specific charts
  evidence/       ← Evidence domain components
  knowledge/      ← Knowledge domain components
  research/       ← Research journey components
  debug/          ← DebugPanel (dev-only)
  ui/             ← ApiErrorBoundary
  charts/         ← (empty)
```

**Finding [LOW-003]:** `components/charts/` directory exists but is empty. Dead directory should be removed.

**Finding [LOW-004]:** Shared UI components (`Button`, `Card`, `Badge`) exist in both `packages/ui/src/components/` and `apps/studio/src/components/design-system/`. The Studio design-system variants are richer (include `MetricCard`, `ProgressRing`, `Skeleton`, `Timeline`, `EmptyState`, `Avatar`) but there is conceptual duplication. The `packages/ui` variants should either be removed or formally designated as the cross-app primitives with the Studio extending them.

### 5.3 Documentation Structure

**Finding [MEDIUM-003]:** `docs/` at the repo root contains operational documentation for M003 (Bootstrap). All current docs reference a state that is significantly behind the actual implementation (RC1). The `README.md` still shows "M003 Bootstrap" milestone badge and the architecture diagram references the `web/` app as primary frontend whereas `studio/` is now primary.

---

## 6. Naming Consistency

| Area | Finding | Severity |
|------|---------|----------|
| Python modules | `kernel/` not `quantlab_kernel/` | MEDIUM-001 |
| CI coverage threshold | API says ≥70% in ci.yml test step, ≥85% in release.yml, and ≥85% in `pyproject.toml` coverage config | HIGH-003 |
| Docker Compose | Mounts `web` container on port 3000, but Studio runs on 3001 | MEDIUM-004 |
| `.env.example` | Missing `NEXT_PUBLIC_DATA_SOURCE` and Studio port 3001 in `QUANTLAB_CORS_ORIGINS` | MEDIUM-005 |
| Roadmap | Still describes Phase 0/1/2 as "not started"; actual state is RC1 | LOW-005 |

**Finding [HIGH-003]:** The API coverage threshold is inconsistent across three files:
- `ci.yml` test step: `--cov-fail-under=85`
- `release.yml` gate: `--cov-fail-under=70`
- `pyproject.toml` `[tool.coverage.report]`: `fail_under = 85`

This means a release can pass at 70% coverage while the CI and coverage config require 85%.

---

## 7. Recommendations by Severity

### CRITICAL

| ID | Component | Description | Recommendation |
|----|-----------|-------------|----------------|
| CRITICAL-001 | `quantlab-api` | Python version target is `>=3.12` while all dependencies require `>=3.13` | Set `requires-python = ">=3.13"` and update `ruff.target-version`, `black.target-version`, `mypy.python_version` to `py313`/`3.13` in `services/api/pyproject.toml` |

### HIGH

| ID | Component | Description | Recommendation |
|----|-----------|-------------|----------------|
| HIGH-001 | `adapters/types.ts` | `ResearchAdapter` is a monolithic interface (145+ methods) | Decompose into sub-interfaces: `HypothesisAdapter`, `ExecutionAdapter`, `QualificationAdapter`, `EvidenceReviewAdapter`, `ReportAdapter` |
| HIGH-002 | Backend adapters | All domain endpoints return network errors in BACKEND mode; endpoints not implemented | Add FastAPI stubs returning `501 Not Implemented` for all planned M013 endpoints so BACKEND mode gracefully fails |
| HIGH-003 | CI/release.yml | API test coverage floor is 70% in release, 85% in CI | Align all references to ≥85%; update `release.yml` gate job |

### MEDIUM

| ID | Component | Description | Recommendation |
|----|-----------|-------------|----------------|
| MEDIUM-001 | `kernel` package | Module name `kernel` is ambiguous; importable as `import kernel` | Rename source directory to `quantlab_kernel` and update all imports |
| MEDIUM-002 | `AppShell.tsx` | Direct import from `@/lib/mock/services` bypasses adapter abstraction | Route through `notificationsAdapter` from `@/lib/api/adapters` |
| MEDIUM-003 | `docs/` | README and architecture docs reference M003/M012 state; stale | Update README milestone badge, architecture diagram, and service port references |
| MEDIUM-004 | `docker-compose.yml` | `web` container mapped to 3000; Studio runs on 3001 | Add Studio service to Compose or update web service to expose 3001 |
| MEDIUM-005 | `.env.example` | Missing `NEXT_PUBLIC_DATA_SOURCE` and Studio CORS origin | Add both Studio-specific env vars to `.env.example` |

### LOW

| ID | Component | Description | Recommendation |
|----|-----------|-------------|----------------|
| LOW-001 | `error_handler.py` | `type: ignore` for `error.details` assignment | Introduce `ValidationErrorDetails` Pydantic model |
| LOW-002 | `research-workspace` | Cross-package deps not declared in `pyproject.toml` | Add `quantlab-experiment-engine`, `quantlab-evidence-store`, etc. to `[project.dependencies]` |
| LOW-003 | `components/charts/` | Empty directory | Remove directory |
| LOW-004 | `packages/ui/` | Component duplication with `design-system/` | Define ownership policy; remove or document intended relationship |
| LOW-005 | `Roadmap.md` | Phase statuses stale (showing "Not Started" for RC1 work) | Update to reflect actual milestone completion |

---

## 8. Verdict

> **Architecture is production-capable with the above items resolved.**  
> CRITICAL-001 and HIGH-003 are the highest-risk items for Beta stability and must be resolved before Beta release.

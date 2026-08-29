# Architecture Overview

**Document:** ARCH-001  
**Status:** Active  
**Milestone:** M012 – Release Candidate 1 (RC1)  
**Version:** v0.1.0  
**Last Updated:** 2026-08  

---

## System Overview

QuantLab is a quantitative research and algorithmic trading platform built as a monorepo. It follows a layered service-oriented architecture with strict separation of concerns.

```
┌────────────────────────────────────────────────────────────┐
│                        Browser                             │
│                  Next.js 15 (Studio)                       │
│       React 19 · TypeScript · Tailwind v4 · Port 3001      │
└──────────────────────┬─────────────────────────────────────┘
                       │ HTTP / JSON  (X-Request-ID)
                       ▼
┌────────────────────────────────────────────────────────────┐
│                    API Gateway Layer                        │
│           FastAPI · Python 3.13+ · Port 8000               │
│         Uvicorn · Pydantic v2 · CORS · RequestID MW        │
└──────────┬──────────────────────────────┬──────────────────┘
           │                              │
           ▼                              ▼
┌──────────────────┐         ┌──────────────────────────────────┐
│   Data Layer     │         │      Python Research Pipeline     │
│ DuckDB · Polars  │         │   kernel → loader → features     │
└──────────────────┘         │   → experiment-engine             │
                              │   → evidence-store               │
                              │   → validation-engine            │
                              │   → knowledge-engine             │
                              │   → research-workspace           │
                              └──────────────────────────────────┘
```

---

## Dependency Graph (Python Packages)

Arrows indicate `depends on`. No circular dependencies exist.

```
kernel
├── data-loader
├── features
├── reporting
├── dataset-qualification
├── experiment-engine
│   └── evidence-store
│       └── validation-engine
│           └── research-workspace   ← top-level orchestrator
└── knowledge-engine
```

**Resolved install order:**
1. `kernel` (foundation – no quantlab deps)
2. `data-loader`, `features`, `reporting`, `dataset-qualification` (leaf consumers)
3. `experiment-engine`, `evidence-store`, `knowledge-engine` (mid-tier)
4. `validation-engine` (depends on experiment-engine + evidence-store)
5. `research-workspace` (depends on experiment-engine + evidence-store + validation-engine)

**Version matrix:**

| Package | Version | Python requirement |
|---------|---------|---------------------|
| `quantlab-kernel` | 0.1.0 | ≥3.13 |
| `quantlab-data-loader` | 0.1.0 | ≥3.13 |
| `quantlab-features` | 0.1.0 | ≥3.13 |
| `quantlab-reporting` | 0.1.0 | ≥3.13 |
| `quantlab-dataset-qualification` | 0.1.0 | ≥3.13 |
| `quantlab-experiment-engine` | 1.0.0 | ≥3.13 |
| `quantlab-evidence-store` | 1.0.0 | ≥3.13 |
| `quantlab-knowledge-engine` | 1.0.0 | ≥3.13 |
| `quantlab-validation-engine` | 1.0.0 | ≥3.13 |
| `quantlab-research-workspace` | 1.0.0 | ≥3.13 |
| `quantlab-api` | 0.1.0 | ≥3.12 |

> **Note:** `quantlab-api` targets Python ≥3.12 while all packages target ≥3.13.
> This is a known inconsistency (see Open Risks). The API can safely run on 3.13+.

---

## Monorepo Structure

```
quantlab/
├── apps/
│   ├── studio/               # Next.js 15 – Primary research workbench (port 3001)
│   │   └── src/
│   │       ├── app/          # Next.js App Router pages & layouts
│   │       ├── components/   # Feature + design-system components
│   │       │   ├── shell/    # AppShell, Sidebar, TopBar, CommandPalette
│   │       │   ├── design-system/  # Button, Card, Badge, MetricCard …
│   │       │   ├── dashboard/
│   │       │   ├── evidence/
│   │       │   ├── knowledge/
│   │       │   ├── research/
│   │       │   ├── debug/    # DebugPanel (dev-only, Shift+D)
│   │       │   └── ui/       # ApiErrorBoundary
│   │       ├── lib/
│   │       │   ├── api/      # Integration layer (client, adapters, domain fns)
│   │       │   ├── hooks/    # TanStack Query hooks
│   │       │   ├── mock/     # Mock data + services
│   │       │   └── store/    # Zustand UI state
│   │       ├── types/        # App-level TypeScript types
│   │       └── test/         # Vitest test files
│   └── web/                  # Next.js 15 – Public landing (port 3000, stub)
│
├── packages/
│   ├── ui/                   # Shared React components (Button, Card, Badge)
│   ├── types/                # Shared TypeScript types
│   │
│   ├── kernel/               # Python: Config, Events, Logging (foundation)
│   ├── data-loader/          # Python: CSV ingestion
│   ├── features/             # Python: Technical indicators (SMA)
│   ├── reporting/            # Python: Markdown report generation
│   ├── dataset-qualification/ # Python: Scientific dataset suitability checks
│   ├── experiment-engine/    # Python: Experiment lifecycle management
│   ├── evidence-store/       # Python: Immutable filesystem evidence repository
│   ├── knowledge-engine/     # Python: Institutional knowledge with confidence tracking
│   ├── validation-engine/    # Python: Scientific validation domain model
│   └── research-workspace/   # Python: Orchestrator (Hypothesis→Report)
│
├── services/
│   └── api/                  # FastAPI backend (Python 3.13+)
│
├── research-programs/
│   └── RP-001-SMA-Crossover/ # First research program (SMA crossover study)
│
├── plugins/                  # (Reserved) extensible plugin system
├── docs/                     # Documentation (this file)
├── tests/                    # Cross-service integration tests (placeholder)
├── scripts/                  # Developer tooling scripts
├── infrastructure/           # Docker, Compose
└── .github/workflows/        # CI/CD pipelines
```

---

## Integration Layer (Frontend → Backend)

The Studio frontend uses a three-layer API abstraction:

```
React Component
    └── TanStack Query hook     (src/lib/hooks/)
          └── Domain API fn     (src/lib/api/{experiments,evidence,…}.ts)
                └── Adapter     (src/lib/api/adapters/{mock,backend}/)
                      └── Mock service  OR  HTTP ApiClient
```

**Data source switching** via `NEXT_PUBLIC_DATA_SOURCE`:

| Value | Behaviour |
|-------|-----------|
| `MOCK` | (default) Always use mock adapters – no network |
| `BACKEND` | Always use real Python backend |
| `AUTO` | Health-probe backend; fall back to MOCK |

**API client features:**
- Configurable timeout (default 10 s)
- Exponential-backoff retry (3 attempts, 4xx not retried)
- Response validation (`QuantLabApiError` on non-2xx)
- Unique `X-Request-ID` per request
- Auth placeholder (`bearer` / `api_key` scheme interfaces)
- Dev-only request logging + timing store

---

## Technology Decisions

| Concern | Choice | Rationale |
|---------|--------|-----------|
| Frontend framework | Next.js 15 | App Router, RSC, streaming, Turbopack |
| UI primitives | shadcn/ui + Radix UI | Accessible, unstyled, composable |
| CSS | Tailwind CSS v4 | Performant, type-safe tokens |
| State management | Zustand + persist | Lightweight, no boilerplate |
| Data fetching | TanStack Query | Cache, retry, background refetch |
| Animation | Framer Motion | Sidebar, page transitions |
| Backend framework | FastAPI | Async, Pydantic v2, auto-OpenAPI |
| Python runtime | 3.13+ | Latest stable, typed |
| Data engine | DuckDB + Polars | Columnar OLAP, zero-copy Arrow |
| Package manager (TS) | pnpm workspaces | Efficient, workspace-native |
| Python build | hatchling | Lightweight, PEP 517 compliant |
| Type safety (TS) | TypeScript strict | Zero implicit any |
| Type safety (Py) | MyPy strict | Full annotation enforcement |

---

## API Design Principles

1. **Consistent envelope** – All responses wrapped in `ApiResponse<T>`
2. **Versioned prefix** – All routes under `/api/v1/`
3. **Request tracing** – Every request/response carries `X-Request-ID`
4. **Health checks** – Liveness (`/api/v1/health`) and readiness (`/api/v1/health/ready`)
5. **OpenAPI docs** – Auto-generated Swagger UI in development only
6. **Snake → camelCase** – Backend serves snake_case; frontend adapters translate

---

## Quality Gates

| Gate | Tool | Threshold |
|------|------|-----------|
| Frontend lint | ESLint (next/core-web-vitals) | Zero errors |
| Frontend format | Prettier | Zero diff |
| Frontend types | TypeScript strict | Zero errors |
| Frontend tests | Vitest + coverage-v8 | Pass (no coverage floor set in CI) |
| Backend lint | Ruff (E,W,F,I,N,UP,B,C4,SIM,RUF) | Zero errors |
| Backend format | Black | Zero diff |
| Backend types | MyPy strict | Zero errors |
| Backend API tests | Pytest + pytest-cov | ≥70% lines |
| Python package tests | Pytest + pytest-cov | ≥95% lines (per package) |

---

## Observability

| Signal | Mechanism |
|--------|-----------|
| Request tracing | `X-Request-ID` header (frontend injected, backend echoed) |
| Frontend timings | `TimingStore` (200-entry ring buffer, dev-only) |
| Debug panel | `DebugPanel` component – Shift+D, dev-only |
| Structured logging | `logger` (dev: console, prod: no-op) |
| Backend logging | Python stdlib `logging` via `kernel.logging` |
| Health endpoints | `/api/v1/health` (liveness) + `/api/v1/health/ready` (readiness) |

---

## Package Boundaries & Public API Stability

Each Python package exposes **only** what is listed in its `__init__.py.__all__`.  
Consumers must import from the package root — internal module paths are private.

TypeScript packages (`@quantlab/ui`, `@quantlab/types`) expose via their `index.ts` barrel.  
Studio app imports from `@/lib/api` only — never from adapter subpaths.

---

## Future Roadmap (Post-RC1)

| Area | Item | Target |
|------|------|--------|
| Auth | OAuth2 / JWT integration | M013 |
| Database | PostgreSQL + Alembic migrations | M013 |
| API | Domain endpoints (experiments, evidence…) | M013 |
| Coverage | CI coverage gate for Studio (Vitest ≥80%) | M013 |
| Python version | Align `quantlab-api` to ≥3.13 | M013 |
| CI | Monorepo package matrix tests in CI | M014 |
| CI | Coverage upload to Codecov / similar | M014 |
| Observability | OpenTelemetry integration | M015 |
| Security | Dependency audit in CI (Dependabot / pip-audit) | M013 |

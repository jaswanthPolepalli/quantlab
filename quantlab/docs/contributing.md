# Contributing to QuantLab

Thank you for contributing to QuantLab. This guide covers the development workflow, coding standards, and submission process.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Setup](#setup)
3. [Development Workflow](#development-workflow)
4. [Project Layout](#project-layout)
5. [Coding Standards](#coding-standards)
6. [Testing](#testing)
7. [Pull Request Process](#pull-request-process)
8. [Commit Convention](#commit-convention)

---

## Prerequisites

| Tool | Minimum Version | Install |
|------|----------------|---------|
| Node.js | 20.x | [nodejs.org](https://nodejs.org) |
| pnpm | 9.x | `npm install -g pnpm` |
| Python | 3.13+ | [python.org](https://python.org) |
| Git | 2.40+ | [git-scm.com](https://git-scm.com) |
| Docker | 24.x | [docker.com](https://docker.com) *(optional)* |

---

## Setup

```bash
# 1. Clone the repository
git clone <repository-url>
cd quantlab-workspace/quantlab

# 2. Run one-time setup
./scripts/setup.sh
```

This will:
- Install all Node.js dependencies via pnpm
- Create a Python virtual environment at `services/api/.venv`
- Install all Python API dependencies (editable install)

### Python Package Development

Each package in `packages/` has its own virtual environment workflow:

```bash
# Set up a package (example: knowledge-engine)
cd packages/knowledge-engine
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pip install -e "../kernel"   # Install dependencies editably

# Run that package's tests
.venv/bin/pytest
```

See each package's `README.md` for specific install instructions.

---

## Development Workflow

```bash
# Start all services (frontend + backend)
./scripts/dev.sh

# Frontend only (Studio on port 3001)
./scripts/dev.sh --frontend-only

# Backend only (API on port 8000)
./scripts/dev.sh --backend-only
```

### Service URLs

| Service | URL |
|---------|-----|
| Studio (research workbench) | http://localhost:3001 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |

### Data Source Mode (Studio)

Set `NEXT_PUBLIC_DATA_SOURCE` in `apps/studio/.env.local`:

| Value | Behaviour |
|-------|-----------|
| `MOCK` | (default) Uses mock adapters – no network calls |
| `BACKEND` | Uses real Python backend |
| `AUTO` | Health-probes backend; falls back to MOCK |

---

## Project Layout

```
quantlab/
├── apps/studio/         Next.js 15 frontend (port 3001)
├── apps/web/            Next.js public landing (port 3000, stub)
├── packages/            Python + TypeScript packages
│   ├── kernel/          Config, events, logging foundation
│   ├── data-loader/     CSV ingestion
│   ├── features/        Technical indicators
│   ├── reporting/       Markdown report generation
│   ├── dataset-qualification/  Dataset suitability checks
│   ├── experiment-engine/      Experiment lifecycle
│   ├── evidence-store/         Immutable evidence repository
│   ├── knowledge-engine/       Institutional knowledge
│   ├── validation-engine/      Scientific validation domain
│   ├── research-workspace/     Top-level workflow orchestrator
│   ├── ui/              Shared React components
│   └── types/           Shared TypeScript types
├── services/api/        FastAPI backend
├── research-programs/   Active research programs (e.g. RP-001)
├── docs/                Documentation
├── scripts/             Developer tooling
└── infrastructure/      Docker, Compose
```

---

## Coding Standards

### TypeScript / JavaScript

- `strict: true` TypeScript — no implicit `any`
- Prettier for formatting (`printWidth: 100`, double quotes)
- ESLint `next/core-web-vitals` + `next/typescript`
- `import type` for type-only imports
- Named exports preferred over default exports for components
- Components import from `@/lib/api` only — never from adapter subpaths directly

### Python

- Python 3.13+ syntax (`match`, `StrEnum`, modern typing)
- Black for formatting (`line-length: 100`)
- Ruff for linting (E, W, F, I, N, UP, B, C4, SIM, RUF)
- MyPy with `strict = true` — full type annotations required
- Pydantic v2 models for all schemas
- Immutable domain models (`model_config = ConfigDict(frozen=True)`)
- Thread-safe registries using `threading.Lock`
- Editable installs (`pip install -e ".[dev]"`) for local development
- Each package exposes only its `__init__.py.__all__` — internal modules are private

### No Duplication Rule

> If two places do the same thing, one must delegate to the other.  
> Orchestration code does not reimplement — it calls.

---

## Testing

```bash
# Run all tests
./scripts/test.sh

# Run with coverage
./scripts/test.sh --coverage

# Frontend tests only
./scripts/test.sh --frontend-only

# Backend tests only
./scripts/test.sh --backend-only
```

### Coverage Thresholds

| Layer | Framework | Threshold |
|-------|-----------|----|
| Studio (frontend) | Vitest + v8 | Run required (no floor in CI today) |
| FastAPI backend | Pytest + pytest-cov | ≥70% lines |
| Python packages | Pytest + pytest-cov | ≥95% lines |

### Test Naming Convention

- **Unit tests**: `tests/unit/test_<module>.py` or `src/**/*.test.ts`
- **Integration tests**: `tests/integration/test_<feature>.py`
- Test functions: `test_<what>_<condition>_<expected_outcome>()`

### Test Categories (Python markers)

| Marker | Use |
|--------|-----|
| `unit` | No external dependencies |
| `integration` | May use real files/services |
| `e2e` | Full workflow (research programs) |

### Frontend Test Structure

All Studio tests live in `apps/studio/src/test/`. Files:

| File | What it covers |
|------|---------------|
| `api-client.test.ts` | HTTP client: retry, timeout, error mapping |
| `errors.test.ts` | `QuantLabApiError`, `normaliseError`, `codeFromStatus` |
| `env.test.ts` | Data source mode resolution |
| `adapter-mock.test.ts` | All mock adapters (wiring correctness) |
| `api-integration.test.ts` | Full stack: env → adapter → domain fn |
| `mock-services.test.ts` | Mock service layer |
| `evidence-explorer.test.ts` | Evidence explorer adapter |
| `knowledge-explorer.test.ts` | Knowledge explorer adapter |
| `research-journey.test.ts` | Research journey adapter |
| `utils.test.ts` | Utility functions |

---

## Pull Request Process

1. **Branch naming**: `feat/`, `fix/`, `chore/`, `docs/`, `test/` prefixes
2. **PR title**: Follow [Conventional Commits](#commit-convention) format
3. **CI must pass**: All lint, type-check, test, and build jobs
4. **Review**: Minimum 1 approval required
5. **Squash merge**: PRs are squash-merged to maintain a clean history

---

## Commit Convention

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Types

| Type | When to use |
|------|-------------|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `style` | Formatting, no logic change |
| `refactor` | Code restructure, no feature/fix |
| `test` | Adding or fixing tests |
| `chore` | Build, tooling, dependencies |
| `ci` | CI/CD configuration |
| `perf` | Performance improvement |

### Scope Examples

| Scope | Covers |
|-------|--------|
| `api` | FastAPI backend |
| `studio` | Next.js Studio frontend |
| `kernel` | Python kernel package |
| `evidence` | Evidence store package |
| `knowledge` | Knowledge engine package |
| `experiments` | Experiment engine package |
| `validation` | Validation engine package |
| `research` | Research workspace package |
| `rp001` | RP-001 SMA research program |
| `ci` | GitHub Actions workflows |
| `deps` | Dependency updates |

### Examples

```
feat(studio): add evidence comparison view
fix(kernel): prevent config reload race condition
docs(contributing): add Python package dev workflow
chore(deps): upgrade Next.js to 15.3.4
test(evidence): add checksum tamper detection tests
ci: add matrix tests for Python packages
perf(studio): lazy-load recharts via dynamic import
```

---

## Questions?

Open a GitHub Discussion or reach out to the Engineering team.

# QuantLab Onboarding Guide

**Role:** New Engineer / Contributor  
**Time:** ~60 minutes  
**Milestone:** M012 RC1

---

## Overview

This guide takes you from zero to a running QuantLab development environment and your first test pass.

---

## Step 1 – Clone & Enter

```bash
git clone <repository-url>
cd quantlab-workspace/quantlab
```

---

## Step 2 – Check Prerequisites

```bash
node --version     # must be ≥ 20.x
pnpm --version     # must be ≥ 9.x  (install: npm i -g pnpm)
python3 --version  # must be ≥ 3.13
```

---

## Step 3 – One-Time Setup

```bash
./scripts/setup.sh
```

This installs:
- All Node.js/TypeScript dependencies (pnpm)
- Python virtual environment at `services/api/.venv`
- FastAPI backend in editable mode

---

## Step 4 – Start Development Servers

```bash
./scripts/dev.sh
```

| Service | URL | Notes |
|---------|-----|-------|
| Studio (React) | http://localhost:3001 | Main research UI |
| Backend API | http://localhost:8000 | FastAPI |
| API Docs | http://localhost:8000/docs | Dev only |

The Studio defaults to **MOCK mode** — no API calls are made.  
To switch to the real backend, set `NEXT_PUBLIC_DATA_SOURCE=BACKEND` in `apps/studio/.env.local`.

---

## Step 5 – Run All Tests

```bash
./scripts/test.sh
```

Expected output: all frontend and backend tests pass.

---

## Step 6 – Explore the Codebase

### Architecture Mental Model

```
Browser
  → Studio (Next.js, port 3001)
       → Integration Layer (lib/api)
            → Mock Adapters  OR  Real HTTP → Backend (FastAPI, port 8000)
                                                → Python Packages
```

### Key Files to Read First

| File | Why |
|------|-----|
| `docs/architecture.md` | System overview and dependency graph |
| `apps/studio/src/lib/api/` | Integration layer (client, adapters, domain fns) |
| `packages/kernel/README.md` | Foundation config/events framework |
| `packages/evidence-store/README.md` | Immutable evidence architecture |
| `packages/knowledge-engine/README.md` | Knowledge graph and confidence tracking |
| `packages/research-workspace/README.md` | Top-level orchestrator |
| `.env.example` | All environment variables |

### Where Things Live

| What | Where |
|------|-------|
| React components | `apps/studio/src/components/` |
| TanStack Query hooks | `apps/studio/src/lib/hooks/` |
| Domain API functions | `apps/studio/src/lib/api/*.ts` |
| Mock adapters | `apps/studio/src/lib/api/adapters/mock/` |
| Backend adapters | `apps/studio/src/lib/api/adapters/backend/` |
| Python domain packages | `packages/*/src/` |
| FastAPI service | `services/api/src/quantlab_api/` |
| Research programs | `research-programs/RP-001-SMA-Crossover/` |

---

## Step 7 – Make Your First Change

### Frontend (TypeScript)

1. Edit a component in `apps/studio/src/components/`
2. Run `pnpm --filter @quantlab/studio dev` — changes hot-reload
3. Run `pnpm --filter @quantlab/studio test -- --run` to verify tests pass

### Backend (Python)

1. Edit in `services/api/src/quantlab_api/`
2. The server auto-reloads (uvicorn `--reload`)
3. Run `pytest services/api/tests/` to verify

### Python Package

1. Edit in `packages/<pkg>/src/`
2. No restart needed — editable install
3. Run `pytest packages/<pkg>/tests/ --cov=<module> --cov-fail-under=95`

---

## Step 8 – Debug Panel

Open the Studio, press **Shift+D** to open the API Debug Panel:

- See which data source is active (MOCK / BACKEND / AUTO)
- View last 20 API requests with timing and status
- Average response time

---

## Step 9 – Run a Research Program

```bash
# Install research program dependencies (example: RP-001)
cd research-programs/RP-001-SMA-Crossover
pip install -e ".[dev]"      # after installing all dependent packages

# Run the research
python run_research.py

# Run program tests
pytest tests/ -v
```

---

## Conventions to Know

| Convention | Detail |
|-----------|--------|
| **No duplicated logic** | Orchestration code calls; it does not reimplement |
| **≥95% test coverage** | Enforced per Python package (`--cov-fail-under=95`) |
| **Immutable domain models** | Pydantic `frozen=True`; no mutation after construction |
| **Public API only** | Import from package root `__init__.py`, not submodules |
| **Type annotations everywhere** | MyPy strict; no `Any` without justification |
| **Editable installs** | `pip install -e "."` for all local package development |
| **Conventional commits** | `feat(scope): description` — see `contributing.md` |

---

## Getting Help

- Architecture decisions: `03_Architecture/ADR_Index.md`
- Engineering standards: `04_Engineering/Engineering_Standards.md`
- Coding guidelines: `04_Engineering/Coding_Guidelines.md`
- Risk register: `01_Governance/Risk_Register.md`
- Program status: `09_Dashboard/Program_Status.md`

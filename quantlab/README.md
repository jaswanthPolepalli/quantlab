# QuantLab

> Quantitative Research & Algorithmic Trading Platform

[![CI](https://github.com/quantlab/quantlab/actions/workflows/ci.yml/badge.svg)](https://github.com/quantlab/quantlab/actions/workflows/ci.yml)
![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Milestone](https://img.shields.io/badge/milestone-M003_Bootstrap-green)
![License](https://img.shields.io/badge/license-Proprietary-red)

---

## Overview

QuantLab is a production-grade monorepo for quantitative research and algorithmic trading. This repository (`v0.1.0`) establishes the engineering foundation — tooling, structure, CI, and quality gates — with no trading or business logic implemented.

---

## Repository Structure

```
quantlab/
├── apps/
│   └── web/                 # Next.js 15 frontend (React 19, Tailwind v4)
├── packages/
│   ├── ui/                  # Shared UI components (shadcn/ui)
│   └── types/               # Shared TypeScript types
├── services/
│   └── api/                 # FastAPI backend (Python 3.13+)
├── plugins/                 # (Reserved) Plugin system
├── docs/                    # Documentation
├── tests/                   # Cross-service integration tests
├── scripts/                 # Developer tooling
├── infrastructure/          # Docker, Compose
└── .github/workflows/       # CI/CD pipelines
```

---

## Quick Start

### Prerequisites

| Tool | Version |
|------|---------|
| Node.js | ≥ 20.x |
| pnpm | ≥ 9.x |
| Python | ≥ 3.13 |

### Setup

```bash
# One-time setup
./scripts/setup.sh

# Start development servers
./scripts/dev.sh
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 15, React 19, TypeScript |
| Styling | Tailwind CSS v4, shadcn/ui |
| Backend | FastAPI, Python 3.13+, Uvicorn |
| Data | DuckDB, Polars |
| Testing (FE) | Vitest, Testing Library |
| Testing (BE) | Pytest, pytest-cov |
| Linting (FE) | ESLint, Prettier |
| Linting (BE) | Ruff, Black, MyPy |
| Infrastructure | Docker, Docker Compose |
| CI | GitHub Actions |
| Package Manager | pnpm (workspaces) |

---

## Scripts

```bash
./scripts/setup.sh               # One-time dev environment setup
./scripts/dev.sh                 # Start all services
./scripts/dev.sh --frontend-only # Start frontend only
./scripts/dev.sh --backend-only  # Start backend only
./scripts/test.sh                # Run all tests
./scripts/test.sh --coverage     # Run tests with coverage report
./scripts/lint.sh                # Check lint & formatting
./scripts/lint.sh --fix          # Auto-fix lint & formatting issues
```

---

## pnpm Commands

```bash
pnpm dev              # Start Next.js dev server
pnpm build            # Build frontend for production
pnpm lint             # Run ESLint across all workspaces
pnpm format           # Format all files with Prettier
pnpm format:check     # Check formatting without writing
pnpm type-check       # Run TypeScript type checking
pnpm test             # Run all tests
pnpm clean            # Remove all build artifacts
```

---

## CI Pipeline

```
Push / PR
    │
    ├── Lint (ESLint + Prettier)      ──┐
    ├── Lint (Ruff + Black)           ──┤
    │                                   │ parallel
    ├── Type Check (TypeScript)       ──┤
    ├── Type Check (MyPy)             ──┤
    │                                   │
    ├── Test Frontend (Vitest)        ──┤
    ├── Test Backend (Pytest)         ──┤
    │                                   │
    └── Build Frontend (Next.js) ←──────┘
            │
            └── CI Gate ✅
```

---

## Documentation

| Document | Description |
|----------|-------------|
| [Architecture](./docs/architecture.md) | System design & component topology |
| [Contributing](./docs/contributing.md) | Development workflow & standards |
| [Development Setup](./docs/development.md) | Local environment guide |
| [API Reference](./docs/api-reference.md) | REST API documentation |

---

## Milestone Status

| Milestone | Status | Description |
|-----------|--------|-------------|
| M000 | ✅ Done | Workspace |
| M001 | ✅ Done | Engineering Standards |
| M002 | ✅ Done | Prompt Engineering Standards |
| **M003** | ✅ **Done** | **Repository Bootstrap** |
| M004 | 🔜 Next | Configuration Framework |

---

## License

Proprietary – QuantLab. All rights reserved.

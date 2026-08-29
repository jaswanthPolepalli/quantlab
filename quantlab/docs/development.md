# Development Setup Guide

Step-by-step guide to get QuantLab running locally from scratch.

---

## Prerequisites

Install the following tools before proceeding:

```bash
# macOS (Homebrew)
brew install node python@3.13 git

# Install pnpm
npm install -g pnpm@11
```

Verify versions:

```bash
node --version     # ≥ 20.x
pnpm --version     # ≥ 9.x
python3 --version  # ≥ 3.13
```

---

## Quick Start

```bash
# Enter the repository
cd quantlab-workspace/quantlab

# One-time setup (installs all dependencies)
./scripts/setup.sh

# Start development servers
./scripts/dev.sh
```

| Service | URL |
|---------|-----|
| Studio (research workbench) | http://localhost:3001 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |

---

## Manual Setup

### Frontend (Studio)

```bash
# Install Node.js dependencies
pnpm install

# Start Studio with Turbopack
pnpm --filter @quantlab/studio dev
# → http://localhost:3001
```

### Backend API

```bash
cd services/api

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# Install with dev dependencies
pip install -e ".[dev]"

# Start FastAPI dev server
python -m quantlab_api.main
# → http://localhost:8000
# → http://localhost:8000/docs
```

### Python Research Packages

Each package in `packages/` installs independently with editable installs:

```bash
# Example: install kernel + evidence-store
cd packages/kernel
pip install -e ".[dev]"

cd ../evidence-store
pip install -e ".[dev]"
pip install -e "../kernel"   # install kernel dependency editably

# Run tests
pytest
```

**Install order** (respects dependency graph):
1. `kernel`
2. `data-loader`, `features`, `reporting`, `dataset-qualification`
3. `experiment-engine`, `evidence-store`, `knowledge-engine`
4. `validation-engine`
5. `research-workspace`

---

## Environment Variables

Copy `.env.example` to `.env` at the monorepo root and adjust as needed.

### Backend (`services/api/.env`)

```env
QUANTLAB_ENVIRONMENT=development
QUANTLAB_DEBUG=true
QUANTLAB_LOG_LEVEL=debug
QUANTLAB_PORT=8000
QUANTLAB_CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

### Studio (`apps/studio/.env.local`)

```env
# Data source: MOCK | BACKEND | AUTO
NEXT_PUBLIC_DATA_SOURCE=MOCK
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_ENV=development
```

Set `NEXT_PUBLIC_DATA_SOURCE=BACKEND` and start the API to use real data.  
Set `NEXT_PUBLIC_DATA_SOURCE=AUTO` to auto-detect (falls back to MOCK if API unreachable).

---

## Running Tests

```bash
# All tests
./scripts/test.sh

# With coverage
./scripts/test.sh --coverage

# Frontend only
./scripts/test.sh --frontend-only

# Backend only
./scripts/test.sh --backend-only

# A specific Python package
cd packages/knowledge-engine
.venv/bin/pytest --cov=quantlab_knowledge --cov-fail-under=95
```

---

## Lint & Format

```bash
# Check all
./scripts/lint.sh

# Auto-fix all
./scripts/lint.sh --fix

# Frontend only
./scripts/lint.sh --frontend-only

# Backend only
./scripts/lint.sh --backend-only
```

---

## Docker (Alternative)

```bash
# Start all services
cd infrastructure
docker compose up

# Individual services
docker compose up api
docker compose up web
```

---

## Debugging the Studio

Press **Shift+D** anywhere in the Studio to toggle the API Debug Panel.  
The panel shows:
- Active data source mode badge (MOCK / BACKEND / AUTO)
- Last 20 request timings with status, duration, and cache indicator
- Average response time and error count

This panel is rendered only in `NODE_ENV=development`.

---

## IDE Configuration

### VS Code / Zoho Code IDE

Install these extensions:

- **ESLint** (`dbaeumer.vscode-eslint`)
- **Prettier** (`esbenp.prettier-vscode`)
- **Pylance** (`ms-python.vscode-pylance`)
- **Ruff** (`charliermarsh.ruff`)
- **Tailwind CSS IntelliSense** (`bradlc.vscode-tailwindcss`)

Recommended `settings.json`:

```json
{
  "editor.formatOnSave": true,
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.formatOnSave": true
  },
  "python.defaultInterpreterPath": "./services/api/.venv/bin/python"
}
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `pnpm: command not found` | `npm install -g pnpm` |
| `python3: command not found` | Install Python 3.13+ |
| Port 3001 in use | `lsof -ti:3001 \| xargs kill` |
| Port 8000 in use | `lsof -ti:8000 \| xargs kill` |
| `.venv` not found | Run `./scripts/setup.sh` |
| Studio shows MOCK data always | Set `NEXT_PUBLIC_DATA_SOURCE=BACKEND` and start the API |
| Python package import error | Re-install editably: `pip install -e "."` |
| Type errors in IDE | Reload window; ensure `.venv` python is selected |

#!/usr/bin/env bash
# ─── QuantLab – One-time Development Setup ────────────────────────────────────
# Run this once after cloning the repository.
# Usage: ./scripts/setup.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
API_DIR="${REPO_ROOT}/services/api"
VENV="${API_DIR}/.venv"

GREEN='\033[0;32m'; BLUE='\033[0;34m'; YELLOW='\033[0;33m'; BOLD='\033[1m'; RESET='\033[0m'
log()  { echo -e "${BLUE}[setup]${RESET} $*"; }
ok()   { echo -e "${GREEN}[setup]${RESET} $*"; }
warn() { echo -e "${YELLOW}[setup]${RESET} $*"; }

echo ""
echo -e "${BOLD}QuantLab – Development Setup${RESET}"
echo -e "────────────────────────────"
echo ""

# ── Prerequisites check ───────────────────────────────────────────────────────
check_version() {
  local cmd=$1 min=$2
  if ! command -v "$cmd" &>/dev/null; then
    echo -e "${YELLOW}[setup] WARNING: '$cmd' not found. Please install it.${RESET}"
    return
  fi
  ok "$cmd found: $($cmd --version 2>&1 | head -1)"
}
check_version node "20"
check_version pnpm "9"
check_version python3 "3.13"

# ── Node.js / pnpm ────────────────────────────────────────────────────────────
log "Installing Node.js dependencies..."
(cd "${REPO_ROOT}" && pnpm install)
ok "Node.js dependencies installed"

# ── Python virtual environment (API) ─────────────────────────────────────────
log "Creating Python virtual environment at services/api/.venv"
python3 -m venv "${VENV}"

log "Upgrading pip..."
"${VENV}/bin/pip" install --upgrade pip -q

log "Installing Python runtime deps..."
"${VENV}/bin/pip" install \
  fastapi \
  "uvicorn[standard]" \
  pydantic \
  pydantic-settings \
  httpx \
  python-multipart \
  duckdb \
  polars \
  hatchling \
  -q

log "Installing Python dev deps..."
"${VENV}/bin/pip" install \
  pytest \
  pytest-asyncio \
  pytest-cov \
  ruff \
  black \
  mypy \
  -q

log "Installing quantlab-api package (editable)..."
"${VENV}/bin/pip" install -e "${API_DIR}" --no-build-isolation -q

ok "Python API dependencies installed"

# ── Environment file ──────────────────────────────────────────────────────────
if [[ ! -f "${REPO_ROOT}/.env" ]]; then
  log "Creating .env from .env.example..."
  cp "${REPO_ROOT}/.env.example" "${REPO_ROOT}/.env"
  ok ".env created (edit to customise)"
else
  warn ".env already exists — skipping"
fi

# ── Summary ───────────────────────────────────────────────────────────────────
echo ""
echo -e "${BOLD}Setup complete! Next steps:${RESET}"
echo ""
echo "  Start development:  ./scripts/dev.sh"
echo "  Run tests:          ./scripts/test.sh"
echo "  Run lint:           ./scripts/lint.sh"
echo ""
echo -e "${BOLD}Service URLs:${RESET}"
echo "  Studio (research workbench):  http://localhost:3001"
echo "  Backend API:                  http://localhost:8000"
echo "  API Docs (dev only):          http://localhost:8000/docs"
echo ""
warn "The Studio runs in MOCK mode by default."
warn "To use the real backend, set NEXT_PUBLIC_DATA_SOURCE=BACKEND in apps/studio/.env.local"
echo ""

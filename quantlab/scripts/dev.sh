#!/usr/bin/env bash
# ─── QuantLab – Development Startup Script ────────────────────────────────────
# Starts both the frontend and backend in parallel.
# Usage: ./scripts/dev.sh [--frontend-only | --backend-only]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# ── Colours ───────────────────────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
BOLD='\033[1m'
RESET='\033[0m'

log()  { echo -e "${BLUE}[quantlab]${RESET} $*"; }
ok()   { echo -e "${GREEN}[quantlab]${RESET} $*"; }
warn() { echo -e "${YELLOW}[quantlab]${RESET} $*"; }
err()  { echo -e "${RED}[quantlab]${RESET} $*" >&2; }

# ── Argument Parsing ──────────────────────────────────────────────────────────
FRONTEND=true
BACKEND=true

for arg in "$@"; do
  case $arg in
    --frontend-only) BACKEND=false ;;
    --backend-only)  FRONTEND=false ;;
    --help|-h)
      echo "Usage: $0 [--frontend-only|--backend-only|--help]"
      exit 0 ;;
    *)
      err "Unknown argument: $arg"
      exit 1 ;;
  esac
done

# ── Preflight Checks ──────────────────────────────────────────────────────────
log "Running preflight checks..."

if $FRONTEND; then
  if ! command -v pnpm &>/dev/null; then
    err "pnpm not found. Install: npm install -g pnpm"
    exit 1
  fi
fi

if $BACKEND; then
  if ! command -v python3 &>/dev/null; then
    warn "python3 not found – skipping backend"
    BACKEND=false
  fi
fi

# ── Cleanup on exit ───────────────────────────────────────────────────────────
PIDS=()
cleanup() {
  log "Shutting down..."
  for pid in "${PIDS[@]}"; do
    kill "$pid" 2>/dev/null || true
  done
  wait 2>/dev/null || true
  ok "All services stopped."
}
trap cleanup EXIT INT TERM

# ── Start Services ────────────────────────────────────────────────────────────
if $FRONTEND; then
  log "Starting frontend (Next.js 15) on http://localhost:3000"
  (cd "${REPO_ROOT}" && pnpm dev) &
  PIDS+=($!)
fi

if $BACKEND; then
  API_DIR="${REPO_ROOT}/services/api"
  VENV="${API_DIR}/.venv"

  if [[ ! -d "$VENV" ]]; then
    log "Creating Python virtual environment..."
    python3 -m venv "$VENV"
    (source "${VENV}/bin/activate" && pip install -q -e "${API_DIR}[dev]")
    ok "Virtual environment created."
  fi

  log "Starting backend (FastAPI) on http://localhost:8000"
  (source "${VENV}/bin/activate" && cd "${API_DIR}" && \
   QUANTLAB_ENVIRONMENT=development \
   QUANTLAB_LOG_LEVEL=debug \
   python -m quantlab_api.main) &
  PIDS+=($!)
fi

# ── Summary ───────────────────────────────────────────────────────────────────
echo ""
echo -e "${BOLD}QuantLab Development Environment${RESET}"
echo -e "─────────────────────────────────"
$FRONTEND && echo -e "  Frontend  → ${GREEN}http://localhost:3000${RESET}"
$BACKEND  && echo -e "  Backend   → ${GREEN}http://localhost:8000${RESET}"
$BACKEND  && echo -e "  API Docs  → ${GREEN}http://localhost:8000/docs${RESET}"
echo ""
echo "Press Ctrl+C to stop all services."
echo ""

# Wait for all background processes
wait

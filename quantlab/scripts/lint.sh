#!/usr/bin/env bash
# ─── QuantLab – Lint & Format Check Script ────────────────────────────────────
# Usage: ./scripts/lint.sh [--fix | --frontend-only | --backend-only]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
API_DIR="${REPO_ROOT}/services/api"

GREEN='\033[0;32m'; RED='\033[0;31m'; BLUE='\033[0;34m'; RESET='\033[0m'
log() { echo -e "${BLUE}[lint]${RESET} $*"; }
ok()  { echo -e "${GREEN}[lint]${RESET} $*"; }
err() { echo -e "${RED}[lint]${RESET} $*" >&2; }

FRONTEND=true
BACKEND=true
FIX=false

for arg in "$@"; do
  case $arg in
    --fix)           FIX=true ;;
    --frontend-only) BACKEND=false ;;
    --backend-only)  FRONTEND=false ;;
    --help|-h)
      echo "Usage: $0 [--fix | --frontend-only | --backend-only]"
      exit 0 ;;
  esac
done

# ── Find Python venv ──────────────────────────────────────────────────────────
VENV=""
if [[ -x "${API_DIR}/.venv/bin/ruff" ]]; then
  VENV="${API_DIR}/.venv"
elif [[ -x "/tmp/ql_venv2/bin/ruff" ]]; then
  VENV="/tmp/ql_venv2"
fi

FAILED=()

# ── Frontend ──────────────────────────────────────────────────────────────────
if $FRONTEND; then
  log "Linting frontend (ESLint + Prettier)..."
  if $FIX; then
    (cd "${REPO_ROOT}" && pnpm --filter @quantlab/studio lint --fix) || FAILED+=("studio-eslint")
    (cd "${REPO_ROOT}" && pnpm --filter @quantlab/web lint --fix) || FAILED+=("web-eslint")
    (cd "${REPO_ROOT}" && pnpm format) || FAILED+=("prettier")
  else
    (cd "${REPO_ROOT}" && pnpm --filter @quantlab/studio lint) || FAILED+=("studio-eslint")
    (cd "${REPO_ROOT}" && pnpm --filter @quantlab/web lint) || FAILED+=("web-eslint")
    (cd "${REPO_ROOT}" && pnpm format:check) || FAILED+=("prettier")
  fi
fi

# ── Backend ───────────────────────────────────────────────────────────────────
if $BACKEND; then
  if [[ -z "$VENV" ]]; then
    err "Python venv not found. Run ./scripts/setup.sh first."
    exit 1
  fi
  log "Linting backend (Ruff + Black)..."
  if $FIX; then
    (PYTHONPATH="${API_DIR}/src" "${VENV}/bin/ruff" check --fix "${API_DIR}/src" "${API_DIR}/tests") || FAILED+=("ruff")
    ("${VENV}/bin/black" "${API_DIR}/src" "${API_DIR}/tests") || FAILED+=("black")
  else
    (PYTHONPATH="${API_DIR}/src" "${VENV}/bin/ruff" check "${API_DIR}/src" "${API_DIR}/tests") || FAILED+=("ruff")
    ("${VENV}/bin/black" --check "${API_DIR}/src" "${API_DIR}/tests") || FAILED+=("black")
  fi
fi

# ── Summary ───────────────────────────────────────────────────────────────────
if [[ ${#FAILED[@]} -eq 0 ]]; then
  ok "All lint checks passed ✅"
else
  err "Failed: ${FAILED[*]}"
  exit 1
fi

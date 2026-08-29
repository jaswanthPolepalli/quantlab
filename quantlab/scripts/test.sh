#!/usr/bin/env bash
# ─── QuantLab – Test Runner Script ────────────────────────────────────────────
# Runs all tests across the monorepo.
# Usage: ./scripts/test.sh [--frontend-only | --backend-only | --packages-only | --coverage]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
API_DIR="${REPO_ROOT}/services/api"

GREEN='\033[0;32m'; RED='\033[0;31m'; BLUE='\033[0;34m'; BOLD='\033[1m'; RESET='\033[0m'
log()  { echo -e "${BLUE}[test]${RESET} $*"; }
ok()   { echo -e "${GREEN}[test]${RESET} $*"; }
err()  { echo -e "${RED}[test]${RESET} $*" >&2; }

FRONTEND=true
BACKEND=true
PACKAGES=false
COVERAGE=false

for arg in "$@"; do
  case $arg in
    --frontend-only)  BACKEND=false; PACKAGES=false ;;
    --backend-only)   FRONTEND=false; PACKAGES=false ;;
    --packages-only)  FRONTEND=false; BACKEND=false; PACKAGES=true ;;
    --all-packages)   PACKAGES=true ;;
    --coverage)       COVERAGE=true ;;
    --help|-h)
      echo "Usage: $0 [--frontend-only|--backend-only|--packages-only|--all-packages|--coverage]"
      exit 0 ;;
  esac
done

FAILED=()

# ── Find Python venv ──────────────────────────────────────────────────────────
VENV=""
if [[ -x "${API_DIR}/.venv/bin/pytest" ]]; then
  VENV="${API_DIR}/.venv"
elif [[ -x "/tmp/ql_venv2/bin/pytest" ]]; then
  VENV="/tmp/ql_venv2"
fi

# ── Frontend tests ────────────────────────────────────────────────────────────
if $FRONTEND; then
  log "Running Studio tests (Vitest)..."
  if $COVERAGE; then
    (cd "${REPO_ROOT}" && pnpm --filter @quantlab/studio test:ci) || FAILED+=("studio")
    (cd "${REPO_ROOT}" && pnpm --filter @quantlab/web test:ci) || FAILED+=("web")
  else
    (cd "${REPO_ROOT}" && pnpm --filter @quantlab/studio test -- --run) || FAILED+=("studio")
    (cd "${REPO_ROOT}" && pnpm --filter @quantlab/web test -- --run) || FAILED+=("web")
  fi
fi

# ── Backend API tests ─────────────────────────────────────────────────────────
if $BACKEND; then
  if [[ -z "$VENV" ]]; then
    err "Python venv not found. Run ./scripts/setup.sh first."
    exit 1
  fi
  log "Running backend API tests (Pytest) using ${VENV}..."
  if $COVERAGE; then
    (PYTHONPATH="${API_DIR}/src" "${VENV}/bin/pytest" "${API_DIR}/tests" \
     --cov="${API_DIR}/src" --cov-report=term-missing --cov-fail-under=70 -v) || FAILED+=("backend")
  else
    (PYTHONPATH="${API_DIR}/src" "${VENV}/bin/pytest" "${API_DIR}/tests" -v) || FAILED+=("backend")
  fi
fi

# ── Python package tests ──────────────────────────────────────────────────────
if $PACKAGES; then
  log "Running Python package tests..."

  PKG_VENV="${REPO_ROOT}/packages/kernel/.venv"
  if [[ ! -x "${PKG_VENV}/bin/pytest" ]]; then
    err "Package venv not found at ${PKG_VENV}"
    err "Create it: cd packages/kernel && python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'"
    FAILED+=("packages-missing-venv")
  else
    for pkg in data-loader features reporting dataset-qualification \
                experiment-engine evidence-store knowledge-engine \
                validation-engine research-workspace; do
      pkg_dir="${REPO_ROOT}/packages/${pkg}"
      if [[ -d "${pkg_dir}/tests" ]]; then
        log "  Testing ${pkg}..."
        "${PKG_VENV}/bin/pytest" "${pkg_dir}/tests/" \
          --import-mode=importlib \
          --tb=short -q 2>&1 | tail -3 || FAILED+=("pkg:${pkg}")
      fi
    done
  fi
fi

# ── Summary ───────────────────────────────────────────────────────────────────
echo ""
if [[ ${#FAILED[@]} -eq 0 ]]; then
  ok "All tests passed ✅"
else
  err "Failed suites: ${FAILED[*]}"
  exit 1
fi

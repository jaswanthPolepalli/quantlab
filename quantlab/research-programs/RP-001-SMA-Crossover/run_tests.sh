#!/usr/bin/env bash
# ────────────────────────────────────────────────────────────────────────────
# RP-001 SMA Crossover – Test Runner
#
# Runs all RP-001 tests with coverage using the quantlab venv.
# Usage:
#   ./research-programs/RP-001-SMA-Crossover/run_tests.sh
#
# Environment variables (optional):
#   QUANTLAB_VENV  – override path to Python virtual environment
# ────────────────────────────────────────────────────────────────────────────
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

VENV="${QUANTLAB_VENV:-${WORKSPACE_ROOT}/packages/kernel/.venv}"
PYTEST="${VENV}/bin/pytest"

if [[ ! -x "${PYTEST}" ]]; then
  echo "❌  pytest not found at ${PYTEST}"
  echo "    Set QUANTLAB_VENV to the correct virtual environment path."
  exit 1
fi

echo "========================================================================"
echo "  RP-001 – Test Suite"
echo "========================================================================"

"${PYTEST}" \
  "${SCRIPT_DIR}/tests/" \
  --import-mode=importlib \
  --tb=short \
  -v \
  --cov="${SCRIPT_DIR}/run_research.py" \
  --cov-config="${SCRIPT_DIR}/pyproject.toml" \
  --cov-report=term-missing \
  --cov-fail-under=95 \
  "$@"

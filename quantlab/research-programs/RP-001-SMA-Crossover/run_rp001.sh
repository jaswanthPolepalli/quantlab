#!/usr/bin/env bash
# ────────────────────────────────────────────────────────────────────────────
# RP-001 SMA Crossover – Research Program Runner
#
# Executes the complete RP-001 research workflow using the quantlab venv.
# Usage:
#   ./research-programs/RP-001-SMA-Crossover/run_rp001.sh
#
# Environment variables (optional):
#   RP001_DATASET_PATH    – override default OHLCV CSV path
#   RP001_EVIDENCE_ROOT   – override evidence store directory
#   RP001_REPORT_PATH     – override report output path
#   QUANTLAB_VENV         – override path to Python virtual environment
#                           (default: packages/kernel/.venv)
# ────────────────────────────────────────────────────────────────────────────
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"   # quantlab/

VENV="${QUANTLAB_VENV:-${WORKSPACE_ROOT}/packages/kernel/.venv}"
PYTHON="${VENV}/bin/python"

if [[ ! -x "${PYTHON}" ]]; then
  echo "❌  Python not found at ${PYTHON}"
  echo "    Set QUANTLAB_VENV to the correct virtual environment path."
  exit 1
fi

echo "Using Python: $(${PYTHON} --version)"
echo "Workspace:   ${WORKSPACE_ROOT}"
echo ""

"${PYTHON}" "${SCRIPT_DIR}/run_research.py" "$@"

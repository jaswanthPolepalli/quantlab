#!/usr/bin/env bash
# ===========================================================================
# test_m005.sh – Run all M005 package tests in sequence, each in isolation.
# ===========================================================================
set -euo pipefail

VENV="packages/kernel/.venv/bin/pytest"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$SCRIPT_DIR")"
cd "$ROOT"

echo "=================================================================="
echo "  QuantLab M005 – Test Suite"
echo "=================================================================="

FAILED=0

run_suite() {
    local pkg="$1"
    local cov_module="$2"
    echo ""
    echo "── Testing: packages/$pkg ──────────────────────────────────"
    $VENV "packages/$pkg/tests/" \
        --import-mode=importlib \
        --tb=short \
        -v \
        --cov="$cov_module" \
        --cov-report=term-missing \
        --cov-fail-under=95 \
        -p no:cacheprovider \
        || FAILED=$((FAILED + 1))
}

run_suite "data-loader"  "quantlab_data_loader"
run_suite "features"     "quantlab_features"
run_suite "reporting"    "quantlab_reporting"

echo ""
echo "=================================================================="
if [[ $FAILED -eq 0 ]]; then
    echo "  ✅  All test suites passed"
else
    echo "  ❌  $FAILED test suite(s) failed"
fi
echo "=================================================================="

exit $FAILED

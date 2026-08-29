"""
example_qualify_rp001.py
========================
Demonstrates the Dataset Qualification Framework against the existing
RP-001 sample OHLCV dataset.

Expected result: WARNING – Monotonic trend detected.

Usage
-----
::

    python packages/dataset-qualification/examples/example_qualify_rp001.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Path bootstrapping
# ---------------------------------------------------------------------------

_WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
_PACKAGES_DIR = _WORKSPACE_ROOT / "packages"

for _pkg in ("kernel", "dataset-qualification"):
    _src = _PACKAGES_DIR / _pkg / "src"
    if _src.is_dir() and str(_src) not in sys.path:
        sys.path.insert(0, str(_src))

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from kernel.events import EventDispatcher  # noqa: E402

from quantlab_dataset_qualification import (  # noqa: E402
    DatasetQualifier,
    QualificationConfig,
    QualificationStatus,
)

# ---------------------------------------------------------------------------
# Dataset path
# ---------------------------------------------------------------------------

_DATASET_PATH = (
    _PACKAGES_DIR / "data-loader" / "tests" / "fixtures" / "sample_ohlcv.csv"
)

_EVIDENCE_DIR = _PACKAGES_DIR / "dataset-qualification" / "examples" / "evidence"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    print("=" * 70)
    print("QuantLab – Dataset Qualification Framework")
    print("Qualifying: RP-001 Sample OHLCV Dataset")
    print("=" * 70)
    print()

    # Load dataset
    print(f"[1] Loading dataset from: {_DATASET_PATH}")
    df = pd.read_csv(_DATASET_PATH)
    print(f"    Rows: {len(df)} | Columns: {list(df.columns)}")
    print()

    # Subscribe to events
    dispatcher = EventDispatcher()
    events_received: list[str] = []

    def on_qualified(event):
        events_received.append(event.event_type)
        print(f"[EVENT] {event.event_type} – score={event.payload['suitability_score']}")

    def on_rejected(event):
        events_received.append(event.event_type)
        print(f"[EVENT] {event.event_type} – failures={event.payload['failure_count']}")

    dispatcher.subscribe("dataset.qualified", on_qualified)
    dispatcher.subscribe("dataset.rejected", on_rejected)

    # Configure and run qualifier
    config = QualificationConfig(
        min_rows=50,
        warn_rows=100,
        required_features=["open", "high", "low", "close", "volume"],
        evidence_dir=str(_EVIDENCE_DIR),
    )
    qualifier = DatasetQualifier(dispatcher=dispatcher, config=config)

    print("[2] Running qualification checks…")
    report = qualifier.qualify(df, dataset_id="rp001-sample-ohlcv-v1.0")
    print()

    # Display report summary
    print("─" * 70)
    print("QUALIFICATION REPORT SUMMARY")
    print("─" * 70)
    print(f"  Report ID       : {report.report_id}")
    print(f"  Dataset ID      : {report.dataset_id}")
    print(f"  Qualified At    : {report.qualified_at.isoformat()}")
    print(f"  Overall Status  : {report.overall_status.value}")
    print(f"  Suitability Score: {report.suitability_score:.1f} / 100")
    print()

    print("  Dataset Statistics:")
    stats = report.dataset_statistics
    print(f"    Rows           : {stats.row_count}")
    print(f"    Columns        : {stats.column_count}")
    print(f"    Missing Values : {stats.missing_value_count} ({stats.missing_value_pct:.2f}%)")
    print(f"    Duplicate Rows : {stats.duplicate_row_count}")
    print(f"    Date Range     : {stats.date_range_start} → {stats.date_range_end}")
    print(f"    Date Gaps      : {stats.date_gap_count}")
    print(f"    Price Drift    : {stats.price_drift_pct:.2f}%" if stats.price_drift_pct is not None else "    Price Drift    : N/A")
    print(f"    Monotonic ↑    : {stats.is_monotonic_increasing}")
    print(f"    Monotonic ↓    : {stats.is_monotonic_decreasing}")
    print(f"    Outliers       : {stats.outlier_count}")
    print()

    if report.warnings:
        print("  Warnings:")
        for w in report.warnings:
            print(f"    ⚠ {w}")
        print()

    if report.failures:
        print("  Failures:")
        for f in report.failures:
            print(f"    ✗ {f}")
        print()

    if report.recommendations:
        print("  Recommendations:")
        for r in report.recommendations:
            print(f"    → {r}")
        print()

    print("  Per-Check Results:")
    for cr in report.check_results:
        icon = "✓" if cr.status == QualificationStatus.PASS else ("⚠" if cr.status == QualificationStatus.WARNING else "✗")
        print(f"    {icon} [{cr.status.value:7s}] {cr.check_name:25s} – {cr.message}")
    print()

    print("─" * 70)
    print("QUALIFICATION COMPLETE")
    print(f"  Status: {report.overall_status.value}")
    print(f"  Events received: {events_received}")
    print(f"  Evidence dir: {_EVIDENCE_DIR}")
    print("─" * 70)

    # Validate expected result
    assert report.overall_status == QualificationStatus.WARNING, (
        f"Expected WARNING but got {report.overall_status.value}"
    )
    monotonic_cr = next(
        (cr for cr in report.check_results if cr.check_name == "monotonic_behaviour"), None
    )
    assert monotonic_cr is not None
    assert monotonic_cr.status == QualificationStatus.WARNING
    print()
    print("✓ Assertion passed: Expected WARNING – Monotonic trend detected.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python
"""
run_demo.py – QuantLab Milestone M005 End-to-End Demo
======================================================
One-command demonstration of the complete research pipeline:

    CSV → Dataset → Feature → Markdown Report

Usage
-----
::

    # From the quantlab/ directory (packages installed):
    python run_demo.py

    # Or with custom options:
    python run_demo.py \\
        --csv packages/data-loader/tests/fixtures/sample_ohlcv.csv \\
        --output reports/demo_report.md \\
        --window 20 \\
        --log-level INFO

What it does
------------
1.  Boots Kernel: config + logging + event dispatcher.
2.  Subscribes an event logger so every published event is printed.
3.  Loads the sample OHLCV CSV via ``CSVLoader``.
4.  Computes SMA(window) via ``SimpleMovingAverage``.
5.  Generates a Markdown report via ``MarkdownReporter``.
6.  Prints a summary and exits with code 0.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="QuantLab M005 – CSV → Feature → Report demo pipeline"
    )
    parser.add_argument(
        "--csv",
        default="packages/data-loader/tests/fixtures/sample_ohlcv.csv",
        help="Path to the OHLCV CSV file",
    )
    parser.add_argument(
        "--output",
        default="reports/demo_report.md",
        help="Output path for the generated Markdown report",
    )
    parser.add_argument(
        "--window",
        type=int,
        default=20,
        help="SMA window size (default: 20)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level (default: INFO)",
    )
    return parser.parse_args()


# ---------------------------------------------------------------------------
# Demo entry point
# ---------------------------------------------------------------------------


def run(args: argparse.Namespace) -> int:
    """Execute the full pipeline.  Returns exit code (0 = success)."""
    pipeline_start = time.perf_counter()

    # ── 1. Boot Kernel ──────────────────────────────────────────────────────
    from kernel.config import load_config
    from kernel.events import EventDispatcher
    from kernel.logging import configure, get_logger

    config = load_config()

    configure(level=args.log_level)
    logger = get_logger("quantlab.demo")

    logger.info("=" * 60)
    logger.info("QuantLab M005 – Demo Pipeline Starting")
    logger.info("=" * 60)
    logger.info("Kernel config loaded: env=%s log_level=%s", config.environment, config.log_level)

    # ── 2. Event dispatcher with subscriber ─────────────────────────────────
    dispatcher = EventDispatcher()
    published_events: list = []

    def _event_logger(event: object) -> None:
        published_events.append(event)
        # type: ignore[union-attr]
        logger.info("[EVENT] %s | source=%s", event.event_type, event.source)  # type: ignore[attr-defined]

    dispatcher.subscribe("*", _event_logger)
    logger.info("Event dispatcher ready, global subscriber registered")

    # ── 3. Load CSV ──────────────────────────────────────────────────────────
    from quantlab_data_loader import CSVLoader

    csv_path = Path(args.csv)
    logger.info("Stage 1/3 – Loading CSV: '%s'", csv_path)

    loader = CSVLoader(dispatcher=dispatcher, missing_value_strategy="fill")
    dataset = loader.load(csv_path)

    logger.info(
        "CSV loaded: %d rows, date range %s → %s",
        dataset.rows,
        dataset.date_range[0],
        dataset.date_range[1],
    )

    # ── 4. Compute SMA ───────────────────────────────────────────────────────
    from quantlab_features import SimpleMovingAverage

    logger.info("Stage 2/3 – Computing SMA(window=%d)", args.window)
    sma = SimpleMovingAverage(dispatcher=dispatcher, window=args.window)
    enriched_df = sma.compute(dataset.dataframe)

    non_nan = int(enriched_df[sma.output_column].notna().sum())
    logger.info(
        "SMA computed: column='%s', %d/%d rows with value",
        sma.output_column,
        non_nan,
        len(enriched_df),
    )

    # ── 5. Generate report ───────────────────────────────────────────────────
    from quantlab_reporting import MarkdownReporter, ReportContext

    pipeline_duration = time.perf_counter() - pipeline_start

    ctx = ReportContext(
        rows_processed=dataset.rows,
        date_range=dataset.date_range,
        missing_counts=dataset.missing_counts,
        feature_name="SimpleMovingAverage",
        feature_column=sma.output_column,
        feature_window=sma.window,
        feature_rows_with_value=non_nan,
        total_execution_seconds=pipeline_duration,
        configuration={
            "input_csv": str(csv_path),
            "output_report": args.output,
            "sma_window": args.window,
            "log_level": args.log_level,
            "environment": config.environment.value,
        },
        source_path=dataset.source_path,
    )

    logger.info("Stage 3/3 – Generating Markdown report → '%s'", args.output)
    reporter = MarkdownReporter(dispatcher=dispatcher)
    reporter.generate(ctx, output_path=args.output)

    # ── 6. Summary ───────────────────────────────────────────────────────────
    total = time.perf_counter() - pipeline_start

    logger.info("=" * 60)
    logger.info("Pipeline complete in %.4fs", total)
    logger.info("  Rows processed  : %d", dataset.rows)
    logger.info("  Date range      : %s → %s", *dataset.date_range)
    logger.info("  Feature column  : %s (%d values)", sma.output_column, non_nan)
    logger.info("  Events published: %d", len(published_events))
    logger.info("  Report written  : %s", args.output)
    logger.info("=" * 60)

    print(f"\n✅  Pipeline complete in {total:.4f}s")
    print(f"   Report → {Path(args.output).resolve()}\n")

    return 0


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


if __name__ == "__main__":
    sys.exit(run(_parse_args()))

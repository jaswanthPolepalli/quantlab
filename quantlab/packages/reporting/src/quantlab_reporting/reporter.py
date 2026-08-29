"""
quantlab_reporting.reporter
===========================
Markdown report generator for QuantLab Milestone M005.

:class:`MarkdownReporter` accepts a :class:`ReportContext` and writes a
structured Markdown file to disk.  Every stage is logged; a
``report.generated`` event is published on success.

Report structure
----------------
The generated Markdown includes:

* Metadata header (generated timestamp, config used)
* Dataset summary (rows, date range, missing values)
* Feature summary (SMA column, non-NaN count, window)
* Pipeline execution timeline
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from kernel.events import Event, EventDispatcher
from kernel.logging import get_logger

from quantlab_reporting.exceptions import ReportException

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

EVENT_REPORT_GENERATED = "report.generated"
EVENT_REPORT_FAILED = "report.failed"

_SOURCE = "quantlab_reporting.MarkdownReporter"
_logger = get_logger(_SOURCE)


# ---------------------------------------------------------------------------
# ReportContext
# ---------------------------------------------------------------------------


@dataclass
class ReportContext:
    """All data required to generate a pipeline run report.

    Attributes
    ----------
    rows_processed:
        Total rows in the loaded dataset.
    date_range:
        ``(start_iso, end_iso)`` tuple of the dataset's timestamp range.
    missing_counts:
        Per-column NaN counts recorded before any fill/drop strategy.
    feature_name:
        Human-readable feature identifier (e.g. ``"SimpleMovingAverage"``).
    feature_column:
        Name of the column added to the dataframe (e.g. ``"sma_20"``).
    feature_window:
        SMA window size.
    feature_rows_with_value:
        Number of non-NaN rows in the feature column.
    total_execution_seconds:
        Wall-clock seconds for the entire pipeline (load + compute).
    configuration:
        Snapshot of configuration key/value pairs displayed in the report.
    source_path:
        Path to the input CSV file.
    output_path:
        Path where the report was (or will be) written.
    """

    rows_processed: int
    date_range: tuple[str | None, str | None]
    missing_counts: dict[str, int]
    feature_name: str
    feature_column: str
    feature_window: int
    feature_rows_with_value: int
    total_execution_seconds: float
    configuration: dict[str, Any] = field(default_factory=dict)
    source_path: str = ""
    output_path: str = ""


# ---------------------------------------------------------------------------
# MarkdownReporter
# ---------------------------------------------------------------------------


class MarkdownReporter:
    """Generate a Markdown report from a :class:`ReportContext`.

    Parameters
    ----------
    dispatcher:
        Kernel :class:`~kernel.events.EventDispatcher`.
    """

    def __init__(self, dispatcher: EventDispatcher) -> None:
        self._dispatcher = dispatcher

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def generate(self, ctx: ReportContext, *, output_path: str | Path) -> str:
        """Write the Markdown report to *output_path* and return its content.

        Parameters
        ----------
        ctx:
            :class:`ReportContext` populated by the pipeline.
        output_path:
            Destination file path.  Parent directories are created if absent.

        Returns
        -------
        str
            The rendered Markdown content.

        Raises
        ------
        ReportException
            If the file cannot be written.
        """
        report_path = Path(output_path).resolve()
        ctx.output_path = str(report_path)

        _logger.info("MarkdownReporter: generating report → '%s'", report_path)
        start = time.perf_counter()

        try:
            content = self._render(ctx)
            self._write(report_path, content)
        except ReportException as exc:
            duration = time.perf_counter() - start
            _logger.error("MarkdownReporter: report write failed after %.4fs", duration)
            self._publish_failure(str(exc))
            raise
        except Exception as exc:
            duration = time.perf_counter() - start
            msg = f"Report generation failed after {duration:.4f}s: {exc}"
            _logger.error("MarkdownReporter: %s", msg)
            self._publish_failure(msg)
            raise ReportException(msg) from exc

        duration = time.perf_counter() - start
        _logger.info("MarkdownReporter: report written in %.4fs", duration)
        self._publish_generated(ctx, duration)
        return content

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def _render(self, ctx: ReportContext) -> str:
        """Render the full Markdown string from *ctx*."""
        import datetime

        now = datetime.datetime.now(tz=datetime.timezone.utc).isoformat(timespec="seconds")

        lines: list[str] = []

        # ── Header ──────────────────────────────────────────────────────
        lines += [
            "# QuantLab Pipeline Run Report",
            "",
            f"> Generated: {now}  ",
            f"> Source CSV: `{ctx.source_path or 'N/A'}`  ",
            f"> Output: `{ctx.output_path}`",
            "",
        ]

        # ── Dataset Summary ─────────────────────────────────────────────
        lines += [
            "## 1. Dataset Summary",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Rows processed | {ctx.rows_processed:,} |",
            f"| Date range (start) | {ctx.date_range[0] or 'N/A'} |",
            f"| Date range (end) | {ctx.date_range[1] or 'N/A'} |",
            "",
        ]

        # Missing values sub-table
        if ctx.missing_counts:
            lines += [
                "### Missing Values (pre-strategy)",
                "",
                "| Column | Missing Count |",
                "|--------|--------------|",
            ]
            for col, count in ctx.missing_counts.items():
                lines.append(f"| {col} | {count} |")
            lines.append("")
        else:
            lines += ["_No missing-value information available._", ""]

        # ── Feature Summary ─────────────────────────────────────────────
        coverage_pct = (
            f"{100.0 * ctx.feature_rows_with_value / ctx.rows_processed:.1f}%"
            if ctx.rows_processed > 0
            else "N/A"
        )
        lines += [
            "## 2. Feature Summary",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Feature | {ctx.feature_name} |",
            f"| Output column | `{ctx.feature_column}` |",
            f"| Window | {ctx.feature_window} |",
            f"| Rows with value | {ctx.feature_rows_with_value:,} / {ctx.rows_processed:,} ({coverage_pct}) |",
            "",
        ]

        # ── Execution Timeline ───────────────────────────────────────────
        lines += [
            "## 3. Execution",
            "",
            f"| Stage | Duration |",
            f"|-------|----------|",
            f"| Total pipeline | {ctx.total_execution_seconds:.4f}s |",
            "",
        ]

        # ── Configuration ────────────────────────────────────────────────
        if ctx.configuration:
            lines += [
                "## 4. Configuration Used",
                "",
                "| Key | Value |",
                "|-----|-------|",
            ]
            for k, v in ctx.configuration.items():
                lines.append(f"| `{k}` | `{v}` |")
            lines.append("")
        else:
            lines += ["## 4. Configuration Used", "", "_No configuration snapshot provided._", ""]

        lines += ["---", "_QuantLab – Milestone M005_", ""]
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # I/O
    # ------------------------------------------------------------------

    def _write(self, path: Path, content: str) -> None:
        """Write *content* to *path*, creating parent directories as needed."""
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            _logger.debug("MarkdownReporter: wrote %d bytes to '%s'", len(content), path)
        except OSError as exc:
            msg = f"Cannot write report to '{path}': {exc}"
            _logger.error("MarkdownReporter: %s", msg)
            raise ReportException(msg) from exc

    # ------------------------------------------------------------------
    # Event helpers
    # ------------------------------------------------------------------

    def _publish_generated(self, ctx: ReportContext, duration: float) -> None:
        """Publish a ``report.generated`` event."""
        payload: dict[str, Any] = {
            "output_path": ctx.output_path,
            "rows_processed": ctx.rows_processed,
            "feature": ctx.feature_name,
            "duration_seconds": round(duration, 6),
        }
        event = Event(
            event_type=EVENT_REPORT_GENERATED,
            source=_SOURCE,
            payload=payload,
        )
        self._dispatcher.publish(event)
        _logger.debug("MarkdownReporter: published event '%s'", EVENT_REPORT_GENERATED)

    def _publish_failure(self, error_message: str) -> None:
        """Publish a ``report.failed`` event."""
        event = Event(
            event_type=EVENT_REPORT_FAILED,
            source=_SOURCE,
            payload={"error": error_message},
        )
        self._dispatcher.publish(event)
        _logger.debug("MarkdownReporter: published event '%s'", EVENT_REPORT_FAILED)

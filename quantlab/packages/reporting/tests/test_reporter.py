"""
Unit tests for quantlab_reporting.reporter.MarkdownReporter.

Coverage targets
----------------
- Markdown output structure and content validation
- Correct dataset/feature stats in report body
- Parent directory creation
- Event publication (report.generated / report.failed)
- I/O error → ReportException
- Edge case: zero rows / None date range / empty missing_counts
- Empty configuration section
- Logging (no crashes)
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from kernel.events import EventDispatcher
from quantlab_reporting import MarkdownReporter, ReportContext
from quantlab_reporting.exceptions import ReportException
from quantlab_reporting.reporter import (
    EVENT_REPORT_GENERATED,
    EVENT_REPORT_FAILED,
)


# ===========================================================================
# Helpers
# ===========================================================================


def _record_events(dispatcher: EventDispatcher) -> list:
    received: list = []
    dispatcher.subscribe("*", received.append)
    return received


# ===========================================================================
# Report content tests
# ===========================================================================


class TestMarkdownReporterContent:
    """Verify the rendered Markdown contains expected content."""

    def test_returns_string(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        result = reporter.generate(basic_ctx, output_path=tmp_path / "report.md")
        assert isinstance(result, str)

    def test_contains_h1_title(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(basic_ctx, output_path=tmp_path / "report.md")
        assert "# QuantLab Pipeline Run Report" in content

    def test_contains_rows_processed(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(basic_ctx, output_path=tmp_path / "report.md")
        assert "100" in content

    def test_contains_date_range(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(basic_ctx, output_path=tmp_path / "report.md")
        assert "2024-01-02" in content
        assert "2024-05-15" in content

    def test_contains_feature_name(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(basic_ctx, output_path=tmp_path / "report.md")
        assert "SimpleMovingAverage" in content

    def test_contains_sma_column(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(basic_ctx, output_path=tmp_path / "report.md")
        assert "sma_20" in content

    def test_contains_window_size(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(basic_ctx, output_path=tmp_path / "report.md")
        assert "20" in content

    def test_contains_missing_counts(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(basic_ctx, output_path=tmp_path / "report.md")
        assert "open" in content

    def test_contains_execution_time(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(basic_ctx, output_path=tmp_path / "report.md")
        assert "0.1230" in content or "0.123" in content

    def test_contains_configuration_keys(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(basic_ctx, output_path=tmp_path / "report.md")
        assert "sma_window" in content
        assert "log_level" in content

    def test_empty_missing_counts_shows_placeholder(
        self, reporter: MarkdownReporter, empty_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(empty_ctx, output_path=tmp_path / "report.md")
        assert "No missing-value information available" in content

    def test_none_date_range_shows_na(
        self, reporter: MarkdownReporter, empty_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(empty_ctx, output_path=tmp_path / "report.md")
        assert "N/A" in content

    def test_empty_configuration_shows_placeholder(
        self, reporter: MarkdownReporter, empty_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(empty_ctx, output_path=tmp_path / "report.md")
        assert "No configuration snapshot provided" in content

    def test_footer_present(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(basic_ctx, output_path=tmp_path / "report.md")
        assert "Milestone M005" in content

    def test_coverage_pct_zero_rows(
        self, reporter: MarkdownReporter, empty_ctx: ReportContext, tmp_path: Path
    ) -> None:
        content = reporter.generate(empty_ctx, output_path=tmp_path / "report_zero.md")
        assert "N/A" in content

    def test_report_exception_str(self) -> None:
        exc = ReportException("something broke")
        assert str(exc) == "something broke"

    def test_general_exception_in_render_raises_report_exception(
        self, dispatcher: EventDispatcher, tmp_path: Path
    ) -> None:
        ctx = ReportContext(
            rows_processed=10,
            date_range=("2024-01-01", "2024-01-10"),
            missing_counts={},
            feature_name="SMA",
            feature_column="sma_5",
            feature_window=5,
            feature_rows_with_value=6,
            total_execution_seconds=0.1,
        )
        rep = MarkdownReporter(dispatcher=dispatcher)
        with patch.object(rep, "_render", side_effect=RuntimeError("render boom")):
            with pytest.raises(ReportException, match="render boom"):
                rep.generate(ctx, output_path=tmp_path / "err.md")


# ===========================================================================
# File I/O tests
# ===========================================================================


class TestMarkdownReporterFileIO:
    def test_file_is_written(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        output = tmp_path / "report.md"
        reporter.generate(basic_ctx, output_path=output)
        assert output.exists()

    def test_file_content_matches_returned_string(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        output = tmp_path / "report.md"
        content = reporter.generate(basic_ctx, output_path=output)
        assert output.read_text(encoding="utf-8") == content

    def test_parent_directories_created(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        output = tmp_path / "nested" / "sub" / "report.md"
        reporter.generate(basic_ctx, output_path=output)
        assert output.exists()

    def test_output_path_stored_in_ctx(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        output = tmp_path / "report.md"
        reporter.generate(basic_ctx, output_path=output)
        assert basic_ctx.output_path != ""

    def test_io_error_raises_report_exception(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        with patch("quantlab_reporting.reporter.Path.write_text", side_effect=OSError("disk full")):
            with pytest.raises(ReportException):
                reporter.generate(basic_ctx, output_path=tmp_path / "report.md")

    def test_string_path_accepted(
        self, reporter: MarkdownReporter, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        output = str(tmp_path / "report.md")
        content = reporter.generate(basic_ctx, output_path=output)
        assert isinstance(content, str)


# ===========================================================================
# Event publication tests
# ===========================================================================


class TestMarkdownReporterEvents:
    def test_report_generated_event_published(
        self, dispatcher: EventDispatcher, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        events = _record_events(dispatcher)
        rep = MarkdownReporter(dispatcher=dispatcher)
        rep.generate(basic_ctx, output_path=tmp_path / "report.md")
        event_types = [e.event_type for e in events]
        assert EVENT_REPORT_GENERATED in event_types

    def test_report_generated_payload(
        self, dispatcher: EventDispatcher, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        events = _record_events(dispatcher)
        rep = MarkdownReporter(dispatcher=dispatcher)
        rep.generate(basic_ctx, output_path=tmp_path / "report.md")
        gen_event = next(e for e in events if e.event_type == EVENT_REPORT_GENERATED)
        assert gen_event.payload["rows_processed"] == 100
        assert gen_event.payload["feature"] == "SimpleMovingAverage"
        assert "duration_seconds" in gen_event.payload

    def test_report_failed_event_on_io_error(
        self, dispatcher: EventDispatcher, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        events = _record_events(dispatcher)
        rep = MarkdownReporter(dispatcher=dispatcher)
        with patch("quantlab_reporting.reporter.Path.write_text", side_effect=OSError("fail")):
            with pytest.raises(ReportException):
                rep.generate(basic_ctx, output_path=tmp_path / "report.md")
        event_types = [e.event_type for e in events]
        assert EVENT_REPORT_FAILED in event_types

    def test_event_source_contains_reporter(
        self, dispatcher: EventDispatcher, basic_ctx: ReportContext, tmp_path: Path
    ) -> None:
        events = _record_events(dispatcher)
        rep = MarkdownReporter(dispatcher=dispatcher)
        rep.generate(basic_ctx, output_path=tmp_path / "report.md")
        gen = next(e for e in events if e.event_type == EVENT_REPORT_GENERATED)
        assert "MarkdownReporter" in gen.source


# ===========================================================================
# Integration: full pipeline in reporting tests
# ===========================================================================


class TestMarkdownReporterIntegration:
    """Test that MarkdownReporter integrates cleanly with loader/feature output."""

    def test_pipeline_report(self, tmp_path: Path) -> None:
        from pathlib import Path as P

        from kernel.events import EventDispatcher
        from quantlab_data_loader import CSVLoader
        from quantlab_features import SimpleMovingAverage

        fixtures = P(__file__).parent.parent.parent / "data-loader" / "tests" / "fixtures"
        dispatcher = EventDispatcher()

        loader = CSVLoader(dispatcher=dispatcher)
        dataset = loader.load(fixtures / "sample_ohlcv.csv")

        sma = SimpleMovingAverage(dispatcher=dispatcher, window=20)
        enriched = sma.compute(dataset.dataframe)

        ctx = ReportContext(
            rows_processed=dataset.rows,
            date_range=dataset.date_range,
            missing_counts=dataset.missing_counts,
            feature_name="SimpleMovingAverage",
            feature_column=sma.output_column,
            feature_window=sma.window,
            feature_rows_with_value=int(enriched[sma.output_column].notna().sum()),
            total_execution_seconds=dataset.load_duration_seconds,
            configuration={"sma_window": 20},
            source_path=dataset.source_path,
        )

        rep = MarkdownReporter(dispatcher=dispatcher)
        output = tmp_path / "integration_report.md"
        content = rep.generate(ctx, output_path=output)

        assert output.exists()
        assert "100" in content
        assert "SimpleMovingAverage" in content
        assert "sma_20" in content

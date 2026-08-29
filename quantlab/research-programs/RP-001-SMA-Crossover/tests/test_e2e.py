"""
End-to-end tests – RP-001 complete research workflow via run_rp001().
"""

from __future__ import annotations

from pathlib import Path

import pytest

from quantlab_evidence import Evidence
from quantlab_experiments import ExperimentStatus
from quantlab_research import ResearchReport
from quantlab_validation.validation_status import ValidationStatus


# ---------------------------------------------------------------------------
# End-to-end workflow
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def rp001_result(tmp_path_factory):
    """Execute run_rp001() once per module and share the result."""
    from run_research import run_rp001

    ev_root = tmp_path_factory.mktemp("evidence")
    rpt_dir = tmp_path_factory.mktemp("reports")
    rpt_path = rpt_dir / "RP-001-report.md"

    report = run_rp001(
        evidence_root=ev_root,
        report_path=rpt_path,
    )
    return report, ev_root, rpt_path


@pytest.mark.e2e
class TestEndToEndWorkflow:
    """Run the complete RP-001 research workflow from entry point to report."""

    # ── Report object ────────────────────────────────────────────────────

    def test_returns_research_report(self, rp001_result):
        report, *_ = rp001_result
        assert isinstance(report, ResearchReport)

    def test_report_id_is_uuid(self, rp001_result):
        import uuid
        report, *_ = rp001_result
        uuid.UUID(report.report_id)

    def test_experiment_status_completed(self, rp001_result):
        report, *_ = rp001_result
        assert report.experiment_result.status == ExperimentStatus.COMPLETED

    def test_validation_status_not_failed(self, rp001_result):
        """Validation must not FAIL – WARNING is acceptable for a monotone dataset."""
        report, *_ = rp001_result
        assert report.validation_summary.status in (
            ValidationStatus.PASSED.value,
            ValidationStatus.WARNING.value,
        )

    def test_evidence_checksum_valid(self, rp001_result):
        """Evidence checksum must pass (verified inside run_rp001 via assert)."""
        report, ev_root, _ = rp001_result
        from quantlab_evidence.store import EvidenceStore

        store = EvidenceStore(str(ev_root), verify_checksums=True)
        ev_list = store.list(experiment_id=report.evidence_summary.experiment_id)
        assert len(ev_list) == 1
        assert ev_list[0].verify_checksum() is True

    def test_report_written_to_disk(self, rp001_result):
        _, _, rpt_path = rp001_result
        assert rpt_path.exists()
        assert rpt_path.stat().st_size > 0

    def test_report_hypothesis_title_present(self, rp001_result):
        report, *_ = rp001_result
        assert "SMA" in report.hypothesis.title

    def test_report_experiment_name_correct(self, rp001_result):
        report, *_ = rp001_result
        assert report.experiment.name == "RP-001-SMA-Crossover-v1"

    def test_report_dataset_version_correct(self, rp001_result):
        report, *_ = rp001_result
        assert report.evidence_summary.dataset_version == "ohlcv-sample-v1.0"

    def test_report_configuration_version_correct(self, rp001_result):
        report, *_ = rp001_result
        assert report.evidence_summary.configuration_version == "cfg-rp001-v1.0"

    def test_report_feature_versions_contain_sma20(self, rp001_result):
        report, *_ = rp001_result
        assert "sma_20" in report.evidence_summary.metrics or \
               any("sma_20" in k for k in report.experiment.feature_versions)

    def test_metrics_total_rows_correct(self, rp001_result):
        report, *_ = rp001_result
        assert report.experiment_result.metrics["total_rows"] == 100.0

    def test_metrics_sma50_valid_rows_positive(self, rp001_result):
        report, *_ = rp001_result
        assert report.experiment_result.metrics["sma_50_valid_rows"] > 0

    def test_markdown_output_not_empty(self, rp001_result):
        report, *_ = rp001_result
        md = report.to_markdown()
        assert len(md) > 500

    def test_markdown_contains_program_title(self, rp001_result):
        report, _, rpt_path = rp001_result
        content = rpt_path.read_text(encoding="utf-8")
        assert "SMA" in content

    def test_evidence_tags_include_rp001(self, rp001_result):
        report, ev_root, _ = rp001_result
        assert "rp-001" in report.evidence_summary.tags

    def test_conclusions_not_empty(self, rp001_result):
        report, *_ = rp001_result
        assert len(report.conclusions) > 0

    def test_recommendations_not_empty(self, rp001_result):
        report, *_ = rp001_result
        assert len(report.recommendations) > 0


# ---------------------------------------------------------------------------
# Failure scenarios
# ---------------------------------------------------------------------------


@pytest.mark.e2e
class TestFailureScenarios:
    """Tests for expected failure modes in the workflow."""

    def test_missing_dataset_raises(self, tmp_path: Path):
        from run_research import run_rp001

        with pytest.raises(Exception):
            run_rp001(
                dataset_path=tmp_path / "nonexistent.csv",
                evidence_root=tmp_path / "evidence",
                report_path=tmp_path / "report.md",
            )

    def test_invalid_csv_raises_schema_error(self, tmp_path: Path):
        from run_research import run_rp001
        from quantlab_data_loader.exceptions import SchemaValidationException

        bad_csv = tmp_path / "bad.csv"
        bad_csv.write_text("col_a,col_b\n1,2\n3,4\n")

        with pytest.raises(SchemaValidationException):
            run_rp001(
                dataset_path=bad_csv,
                evidence_root=tmp_path / "evidence",
                report_path=tmp_path / "report.md",
            )


# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestUtilityHelpers:
    """Tests for standalone helper functions in run_research.py."""

    def test_resolve_git_commit_returns_string(self):
        from run_research import _resolve_git_commit

        commit = _resolve_git_commit()
        assert isinstance(commit, str)
        assert len(commit) > 0

    def test_build_experiment_metrics_keys(self, loaded_dataset):
        from run_research import _build_experiment_metrics

        import pandas as pd

        df = pd.DataFrame({
            "close": range(102),
            "sma_20": [None] * 19 + list(range(83)),
            "sma_50": [None] * 49 + list(range(53)),
            "crossover_signal": [0] * 49 + [1] * 53,
        })
        metrics = _build_experiment_metrics(df, loaded_dataset)
        expected_keys = {
            "total_rows",
            "sma_20_valid_rows",
            "sma_50_valid_rows",
            "bullish_signal_rows",
            "bearish_signal_rows",
            "crossover_events",
            "bullish_pct",
            "bearish_pct",
            "signal_coverage_pct",
            "missing_values_total",
        }
        assert expected_keys.issubset(set(metrics.keys()))

    def test_build_experiment_metrics_total_rows(self, loaded_dataset):
        from run_research import _build_experiment_metrics

        import pandas as pd

        df = pd.DataFrame({
            "close": range(102),
            "sma_20": list(range(102)),
            "sma_50": list(range(102)),
            "crossover_signal": [1] * 102,
        })
        metrics = _build_experiment_metrics(df, loaded_dataset)
        assert metrics["total_rows"] == 102.0

    def test_build_report_content_returns_tuple(self, enriched_df, loaded_dataset):
        from run_research import _build_report_content

        from quantlab_validation.validation import Validation
        from quantlab_validation.validation_request import ValidationType
        from quantlab_validation.validation_status import ValidationStatus

        v = Validation(
            request_id="r",
            experiment_id="e",
            evidence_id="ev",
            validation_type=ValidationType.CONFIDENCE,
        )
        v = v.with_status(ValidationStatus.PASSED)

        crossover_events = 7
        conclusions, warnings, recommendations = _build_report_content(
            df=enriched_df,
            crossover_events=crossover_events,
            dataset=loaded_dataset,
            validation=v,
        )
        assert isinstance(conclusions, list)
        assert isinstance(warnings, list)
        assert isinstance(recommendations, list)
        assert len(conclusions) > 0
        assert len(recommendations) > 0

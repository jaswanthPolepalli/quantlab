"""
Unit tests – RP-001 Report generation.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from quantlab_research import ResearchReport, ResearchWorkspace
from quantlab_validation.validation_request import ValidationType
from quantlab_validation.validation_status import ValidationStatus


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _full_workflow(workspace: ResearchWorkspace, tmp_path: Path | None = None):
    """Run the complete workflow and return (report, hypothesis, experiment, evidence, validation)."""
    h = workspace.create_hypothesis(
        title="SMA crossover encodes directional information",
        description="20/50 SMA crossover study on sample OHLCV data.",
        author="QuantLab RP-001",
        success_criteria=["SMA computed without error", "Evidence checksum verified"],
        assumptions=["No look-ahead bias"],
        expected_outcomes=["Crossover events detected"],
    )
    exp = workspace.create_experiment(
        hypothesis_id=h.id,
        name="RP-001-SMA-Crossover-v1",
        description="Controlled SMA-20/SMA-50 crossover study.",
        dataset_version="ohlcv-sample-v1.0",
        configuration_version="cfg-rp001-v1.0",
        git_commit="abc1234",
        parameters={"fast_window": 20, "slow_window": 50},
        feature_versions={"sma_20": "1.0.0", "sma_50": "1.0.0"},
    )
    result = workspace.execute_experiment(
        exp.experiment_id,
        lambda e: {
            "total_rows": 102.0,
            "crossover_events": 7.0,
            "bullish_signal_rows": 52.0,
            "bearish_signal_rows": 1.0,
        },
    )
    evidence = workspace.store_evidence(
        exp.experiment_id,
        result,
        notes="RP-001 run",
        tags=["sma", "crossover", "rp-001"],
    )
    validation = workspace.run_validation(
        experiment_id=exp.experiment_id,
        evidence_id=evidence.evidence_id,
        validation_type=ValidationType.CONFIDENCE,
        requested_by="test-runner",
    )

    output_path = str(tmp_path / "report.md") if tmp_path is not None else None
    report = workspace.generate_report(
        hypothesis_id=h.id,
        experiment_id=exp.experiment_id,
        evidence_id=evidence.evidence_id,
        validation_id=validation.validation_id,
        conclusions=["SMA-20 and SMA-50 computed without error."],
        warnings=["Small dataset – limited statistical power."],
        recommendations=["Extend to multi-year dataset for RP-002."],
        output_path=output_path,
    )
    return report, h, exp, evidence, validation


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestReportGeneration:
    """Tests for generate_report() via ResearchWorkspace."""

    def test_generate_report_returns_research_report(
        self, workspace: ResearchWorkspace
    ):
        report, *_ = _full_workflow(workspace)
        assert isinstance(report, ResearchReport)

    def test_report_has_uuid_id(self, workspace: ResearchWorkspace):
        import uuid
        report, *_ = _full_workflow(workspace)
        uuid.UUID(report.report_id)  # raises if invalid

    def test_report_hypothesis_matches(self, workspace: ResearchWorkspace):
        report, h, *_ = _full_workflow(workspace)
        assert report.hypothesis.id == h.id
        assert report.hypothesis.title == h.title

    def test_report_experiment_matches(self, workspace: ResearchWorkspace):
        report, _, exp, *_ = _full_workflow(workspace)
        assert report.experiment.experiment_id == exp.experiment_id
        assert report.experiment.name == exp.name

    def test_report_evidence_summary_id_matches(self, workspace: ResearchWorkspace):
        report, _, _, evidence, _ = _full_workflow(workspace)
        assert report.evidence_summary.evidence_id == evidence.evidence_id

    def test_report_validation_summary_id_matches(self, workspace: ResearchWorkspace):
        report, *_, validation = _full_workflow(workspace)
        assert report.validation_summary.validation_id == validation.validation_id

    def test_report_conclusions_stored(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        assert any("SMA-20" in c for c in report.conclusions)

    def test_report_warnings_stored(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        assert any("Small dataset" in w for w in report.warnings)

    def test_report_recommendations_stored(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        assert any("multi-year" in r.lower() for r in report.recommendations)

    def test_report_generated_at_is_timezone_aware(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        assert report.generated_at.tzinfo is not None


# ---------------------------------------------------------------------------
# Markdown rendering
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestMarkdownRendering:
    """Tests for the to_markdown() output."""

    def test_to_markdown_returns_string(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        md = report.to_markdown()
        assert isinstance(md, str)
        assert len(md) > 100

    def test_markdown_contains_report_id(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        md = report.to_markdown()
        assert report.report_id in md

    def test_markdown_contains_hypothesis_title(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        md = report.to_markdown()
        assert "SMA crossover encodes directional information" in md

    def test_markdown_contains_experiment_name(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        md = report.to_markdown()
        assert "RP-001-SMA-Crossover-v1" in md

    def test_markdown_contains_dataset_version(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        md = report.to_markdown()
        assert "ohlcv-sample-v1.0" in md

    def test_markdown_contains_evidence_section(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        md = report.to_markdown()
        assert "Evidence Summary" in md

    def test_markdown_contains_validation_section(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        md = report.to_markdown()
        assert "Validation Summary" in md

    def test_markdown_contains_conclusions_section(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        md = report.to_markdown()
        assert "Conclusions" in md

    def test_markdown_contains_recommendations_section(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        md = report.to_markdown()
        assert "Recommendations" in md

    def test_markdown_ends_with_newline(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        md = report.to_markdown()
        assert md.endswith("\n")

    def test_to_dict_returns_dict(self, workspace: ResearchWorkspace):
        report, *_ = _full_workflow(workspace)
        d = report.to_dict()
        assert isinstance(d, dict)
        assert "report_id" in d
        assert "hypothesis" in d
        assert "experiment" in d


# ---------------------------------------------------------------------------
# Report file output
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestReportFileOutput:
    """Tests for report writing to disk."""

    def test_report_written_to_disk(self, workspace: ResearchWorkspace, tmp_path: Path):
        _full_workflow(workspace, tmp_path=tmp_path)
        report_file = tmp_path / "report.md"
        assert report_file.exists()

    def test_report_file_content_not_empty(
        self, workspace: ResearchWorkspace, tmp_path: Path
    ):
        _full_workflow(workspace, tmp_path=tmp_path)
        report_file = tmp_path / "report.md"
        content = report_file.read_text(encoding="utf-8")
        assert len(content) > 100

    def test_report_file_contains_report_id(
        self, workspace: ResearchWorkspace, tmp_path: Path
    ):
        report, *_ = _full_workflow(workspace, tmp_path=tmp_path)
        report_file = tmp_path / "report.md"
        content = report_file.read_text(encoding="utf-8")
        assert report.report_id in content

"""
tests/test_coverage_supplement.py
====================================
Supplemental tests to push branch/line coverage to >= 95 %.

Tests edge-cases and branches not exercised by the main test modules.
"""

from __future__ import annotations

import os
import pytest

from quantlab_research.workspace import ResearchWorkspace
from quantlab_research.exceptions import ReportGenerationException
from quantlab_research.report import (
    ResearchReportRenderer,
    _status_badge,
    _fmt_dur,
    _bullet_list,
)
from quantlab_validation.validation_request import ValidationType
from quantlab_validation.validation_result import ValidationResult
from quantlab_validation.validation_status import ValidationStatus
from quantlab_validation.validation import Validation


# ---------------------------------------------------------------------------
# report output path edge-cases
# ---------------------------------------------------------------------------


class TestReportOutputPath:
    def test_output_path_nested_dirs_created(
        self, workspace, hypothesis, completed_validation, tmp_path
    ):
        experiment, result, evidence, validation = completed_validation
        nested = str(tmp_path / "a" / "b" / "c" / "report.md")
        workspace.generate_report(
            hypothesis_id=hypothesis.id,
            experiment_id=experiment.experiment_id,
            evidence_id=evidence.evidence_id,
            validation_id=validation.validation_id,
            output_path=nested,
        )
        assert os.path.isfile(nested)

    def test_output_path_write_failure_raises(
        self, workspace, hypothesis, completed_validation
    ):
        experiment, result, evidence, validation = completed_validation
        with pytest.raises(ReportGenerationException):
            workspace.generate_report(
                hypothesis_id=hypothesis.id,
                experiment_id=experiment.experiment_id,
                evidence_id=evidence.evidence_id,
                validation_id=validation.validation_id,
                output_path="/nonexistent_root_dir_xyz/report.md",
            )


# ---------------------------------------------------------------------------
# run_validation – validation found via val_registry fallback
# ---------------------------------------------------------------------------


class TestValidationLookupFallback:
    def test_report_uses_val_registry_fallback(
        self, workspace, hypothesis, stored_evidence, tmp_path
    ):
        """Validate that generate_report falls back to val_registry.get()."""
        experiment, result, evidence = stored_evidence
        validation = workspace.run_validation(
            experiment.experiment_id,
            evidence.evidence_id,
            ValidationType.WALK_FORWARD,
            requested_by="r@q.io",
        )
        # Remove from _validations dict to force fallback
        workspace._validations.pop(validation.validation_id, None)

        report = workspace.generate_report(
            hypothesis_id=hypothesis.id,
            experiment_id=experiment.experiment_id,
            evidence_id=evidence.evidence_id,
            validation_id=validation.validation_id,
        )
        assert report.validation_summary.validation_id == validation.validation_id


# ---------------------------------------------------------------------------
# Renderer branch – validation result is None
# ---------------------------------------------------------------------------


class TestValidationSummaryNullResult:
    def test_report_with_no_result_on_validation(
        self, workspace, hypothesis, stored_evidence
    ):
        """ValidationSummaryRecord with all-empty fields should render cleanly."""
        from quantlab_research.report import (
            EvidenceSummaryRecord,
            ResearchReport,
            ValidationSummaryRecord,
        )
        from quantlab_experiments.hypothesis import Hypothesis

        experiment, result, evidence = stored_evidence
        ev_summary = EvidenceSummaryRecord(
            evidence_id=evidence.evidence_id,
            experiment_id=evidence.experiment_id,
            hypothesis_id=evidence.hypothesis_id,
            dataset_version=evidence.dataset_version,
            configuration_version=evidence.configuration_version,
            git_commit=evidence.git_commit,
        )
        val_summary = ValidationSummaryRecord(
            validation_id="val-x",
            validation_type="CUSTOM",
            status="PASSED",
        )
        report = ResearchReport(
            hypothesis=hypothesis,
            experiment=workspace.experiment_registry.get(experiment.experiment_id),
            experiment_result=result,
            evidence_summary=ev_summary,
            validation_summary=val_summary,
        )
        md = report.to_markdown()
        assert "Research Report" in md


# ---------------------------------------------------------------------------
# Renderer – experiment with parameters, metrics, errors, warnings
# ---------------------------------------------------------------------------


class TestRendererExperimentWithMetrics:
    def test_experiment_metrics_rendered(self, full_workflow):
        report, *_ = full_workflow
        md = report.to_markdown()
        # Metrics from _default_fn: sharpe_ratio and max_drawdown
        assert "sharpe_ratio" in md or "Metrics" in md

    def test_experiment_parameters_rendered(self, full_workflow):
        report, hypothesis, experiment, *_ = full_workflow
        md = report.to_markdown()
        assert "Parameters" in md


# ---------------------------------------------------------------------------
# status_badge edge-cases
# ---------------------------------------------------------------------------


class TestStatusBadgeEdgeCases:
    def test_passed_badge(self):
        badge = _status_badge("PASSED")
        assert "brightgreen" in badge

    def test_warning_badge(self):
        badge = _status_badge("WARNING")
        assert "yellow" in badge

    def test_cancelled_badge(self):
        badge = _status_badge("CANCELLED")
        assert "lightgrey" in badge

    def test_running_badge(self):
        badge = _status_badge("RUNNING")
        assert "blue" in badge

    def test_queued_badge(self):
        badge = _status_badge("QUEUED")
        assert "yellow" in badge

    def test_created_badge(self):
        badge = _status_badge("CREATED")
        assert "lightblue" in badge


# ---------------------------------------------------------------------------
# _fmt_dur edge cases
# ---------------------------------------------------------------------------


class TestFmtDur:
    def test_exactly_one_second(self):
        s = _fmt_dur(1.0)
        assert "s" in s

    def test_many_seconds(self):
        s = _fmt_dur(120.5)
        assert "120.500 s" in s

    def test_milliseconds(self):
        s = _fmt_dur(0.001)
        assert "ms" in s


# ---------------------------------------------------------------------------
# ResearchWorkspace.__repr__
# ---------------------------------------------------------------------------


class TestWorkspaceRepr:
    def test_repr_after_workflow(self, workspace, hypothesis, completed_validation):
        r = repr(workspace)
        assert "ResearchWorkspace" in r
        assert "hypotheses=1" in r


# ---------------------------------------------------------------------------
# Validation summary with all optional fields populated
# ---------------------------------------------------------------------------


class TestValidationSummaryFull:
    def test_summary_with_all_fields(
        self, workspace, hypothesis, stored_evidence
    ):
        experiment, result, evidence = stored_evidence

        def full_fn(val: Validation) -> ValidationResult:
            return ValidationResult(
                validation_id=val.validation_id,
                overall_status=ValidationStatus.WARNING,
                confidence_score=0.88,
                warnings=("w1", "w2"),
                errors=("e1",),
                metrics={"ic": 0.12, "sharpe": 1.1},
                recommendations=("Use longer window.",),
                summary="Passed with caveats.",
            )

        validation = workspace.run_validation(
            experiment.experiment_id,
            evidence.evidence_id,
            ValidationType.CONFIDENCE,
            requested_by="r@q.io",
            validation_fn=full_fn,
        )
        report = workspace.generate_report(
            hypothesis_id=hypothesis.id,
            experiment_id=experiment.experiment_id,
            evidence_id=evidence.evidence_id,
            validation_id=validation.validation_id,
        )
        md = report.to_markdown()
        assert "Passed with caveats." in md
        assert "w1" in md
        assert "e1" in md
        assert "Use longer window." in md

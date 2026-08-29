"""
tests/test_report.py
======================
Unit tests for ResearchReport and ResearchReportRenderer.

Coverage target: ≥ 95 % of quantlab_research.report
"""

from __future__ import annotations

import pytest

from quantlab_research.report import (
    EvidenceSummaryRecord,
    ResearchReport,
    ResearchReportRenderer,
    ValidationSummaryRecord,
    _bullet_list,
    _fmt_dur,
    _fmt_ts,
    _md_table,
    _section,
    _status_badge,
)


# ===========================================================================
# EvidenceSummaryRecord
# ===========================================================================


class TestEvidenceSummaryRecord:
    def test_to_dict_tags_as_list(self):
        ev = EvidenceSummaryRecord(
            evidence_id="ev-1",
            experiment_id="exp-1",
            hypothesis_id="hyp-1",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc",
            tags=("prod",),
        )
        d = ev.to_dict()
        assert isinstance(d["tags"], list)
        assert d["tags"] == ["prod"]

    def test_default_fields(self):
        ev = EvidenceSummaryRecord(
            evidence_id="ev-1",
            experiment_id="exp-1",
            hypothesis_id="hyp-1",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc",
        )
        assert ev.version == 1
        assert ev.metrics == {}
        assert ev.notes == ""


# ===========================================================================
# ValidationSummaryRecord
# ===========================================================================


class TestValidationSummaryRecord:
    def test_to_dict_lists(self):
        vs = ValidationSummaryRecord(
            validation_id="val-1",
            validation_type="WALK_FORWARD",
            status="PASSED",
            warnings=("w1",),
            errors=("e1",),
            recommendations=("r1",),
        )
        d = vs.to_dict()
        assert isinstance(d["warnings"], list)
        assert isinstance(d["errors"], list)
        assert isinstance(d["recommendations"], list)

    def test_confidence_score_none_by_default(self):
        vs = ValidationSummaryRecord(
            validation_id="val-1",
            validation_type="CONFIDENCE",
            status="PASSED",
        )
        assert vs.confidence_score is None


# ===========================================================================
# ResearchReport
# ===========================================================================


class TestResearchReport:
    def test_to_dict_returns_dict(self, full_workflow):
        report, *_ = full_workflow
        d = report.to_dict()
        assert isinstance(d, dict)
        assert "report_id" in d
        assert "hypothesis" in d
        assert "experiment" in d

    def test_to_markdown_returns_string(self, full_workflow):
        report, *_ = full_workflow
        md = report.to_markdown()
        assert isinstance(md, str)
        assert "Research Report" in md

    def test_repr(self, full_workflow):
        report, *_ = full_workflow
        r = repr(report)
        assert "ResearchReport" in r

    def test_generated_at_utc(self, full_workflow):
        report, *_ = full_workflow
        assert report.generated_at.tzinfo is not None

    def test_report_id_is_uuid(self, full_workflow):
        import uuid
        report, *_ = full_workflow
        uuid.UUID(report.report_id)  # should not raise


# ===========================================================================
# ResearchReportRenderer
# ===========================================================================


class TestResearchReportRenderer:
    def test_render_contains_hypothesis_title(self, full_workflow):
        report, hypothesis, *_ = full_workflow
        renderer = ResearchReportRenderer()
        md = renderer.render(report)
        assert hypothesis.title in md

    def test_render_contains_experiment_name(self, full_workflow):
        report, hypothesis, experiment, *_ = full_workflow
        renderer = ResearchReportRenderer()
        md = renderer.render(report)
        assert experiment.name in md

    def test_render_contains_evidence_id(self, full_workflow):
        report, hypothesis, experiment, result, evidence, *_ = full_workflow
        renderer = ResearchReportRenderer()
        md = renderer.render(report)
        assert evidence.evidence_id in md

    def test_render_contains_validation_id(self, full_workflow):
        report, hypothesis, experiment, result, evidence, validation = full_workflow
        renderer = ResearchReportRenderer()
        md = renderer.render(report)
        assert validation.validation_id in md

    def test_render_contains_conclusions(self, full_workflow):
        report, *_ = full_workflow
        renderer = ResearchReportRenderer()
        md = renderer.render(report)
        for c in report.conclusions:
            assert c in md

    def test_render_contains_warnings(self, full_workflow):
        report, *_ = full_workflow
        renderer = ResearchReportRenderer()
        md = renderer.render(report)
        for w in report.warnings:
            assert w in md

    def test_render_contains_recommendations(self, full_workflow):
        report, *_ = full_workflow
        renderer = ResearchReportRenderer()
        md = renderer.render(report)
        for r in report.recommendations:
            assert r in md

    def test_render_with_no_conclusions(self, workspace, hypothesis, completed_validation):
        experiment, result, evidence, validation = completed_validation
        report = workspace.generate_report(
            hypothesis_id=hypothesis.id,
            experiment_id=experiment.experiment_id,
            evidence_id=evidence.evidence_id,
            validation_id=validation.validation_id,
        )
        renderer = ResearchReportRenderer()
        md = renderer.render(report)
        assert "Conclusions" in md

    def test_render_with_confidence_score(self, workspace, stored_evidence, hypothesis):
        """Validation with a confidence score renders the field."""
        from quantlab_validation.validation import Validation
        from quantlab_validation.validation_result import ValidationResult
        from quantlab_validation.validation_status import ValidationStatus

        experiment, result, evidence = stored_evidence
        from quantlab_validation.validation_request import ValidationType

        def conf_fn(val: Validation) -> ValidationResult:
            return ValidationResult(
                validation_id=val.validation_id,
                overall_status=ValidationStatus.PASSED,
                confidence_score=0.92,
                metrics={"ic": 0.15},
                recommendations=("Increase window size.",),
                summary="High confidence result.",
            )

        validation = workspace.run_validation(
            experiment.experiment_id,
            evidence.evidence_id,
            ValidationType.CONFIDENCE,
            requested_by="researcher@quantlab.io",
            validation_fn=conf_fn,
        )
        report = workspace.generate_report(
            hypothesis_id=hypothesis.id,
            experiment_id=experiment.experiment_id,
            evidence_id=evidence.evidence_id,
            validation_id=validation.validation_id,
            conclusions=["Supported."],
        )
        md = report.to_markdown()
        assert "0.9200" in md
        assert "High confidence result." in md

    def test_render_experiment_with_errors(self, workspace, hypothesis):
        """A failed experiment renders error messages."""
        from quantlab_validation.validation_request import ValidationType as VT

        exp = workspace.create_experiment(
            hypothesis_id=hypothesis.id,
            name="FailedExp",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc",
        )
        exp = workspace.experiment_registry.get(exp.experiment_id)

        def _boom(e):
            raise RuntimeError("boom")

        result = workspace.execute_experiment(exp.experiment_id, _boom)
        # Store evidence on failed result (metrics are empty)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        validation = workspace.run_validation(
            exp.experiment_id,
            evidence.evidence_id,
            VT.CUSTOM,
            requested_by="r@q.io",
        )
        report = workspace.generate_report(
            hypothesis_id=hypothesis.id,
            experiment_id=exp.experiment_id,
            evidence_id=evidence.evidence_id,
            validation_id=validation.validation_id,
        )
        md = report.to_markdown()
        assert "FAILED" in md or "boom" in md

    def test_render_toc_present(self, full_workflow):
        report, *_ = full_workflow
        md = report.to_markdown()
        assert "Table of Contents" in md

    def test_render_assumptions_listed(self, full_workflow):
        report, hypothesis, *_ = full_workflow
        md = report.to_markdown()
        for assumption in hypothesis.assumptions:
            assert assumption in md

    def test_render_expected_outcomes(self, full_workflow):
        report, hypothesis, *_ = full_workflow
        md = report.to_markdown()
        for outcome in hypothesis.expected_outcomes:
            assert outcome in md

    def test_render_success_criteria(self, full_workflow):
        report, hypothesis, *_ = full_workflow
        md = report.to_markdown()
        for criterion in hypothesis.success_criteria:
            assert criterion in md


# ===========================================================================
# Helper functions
# ===========================================================================


class TestHelpers:
    def test_status_badge_completed(self):
        badge = _status_badge("COMPLETED")
        assert "brightgreen" in badge

    def test_status_badge_failed(self):
        badge = _status_badge("FAILED")
        assert "red" in badge

    def test_status_badge_unknown(self):
        badge = _status_badge("UNKNOWN_STATUS")
        assert "grey" in badge

    def test_status_badge_with_space(self):
        badge = _status_badge("IN PROGRESS")
        assert "img.shields.io" in badge

    def test_fmt_ts_none(self):
        assert _fmt_ts(None) == "—"

    def test_fmt_ts_datetime(self):
        from datetime import UTC, datetime
        dt = datetime(2024, 1, 1, tzinfo=UTC)
        s = _fmt_ts(dt)
        assert "2024" in s

    def test_fmt_dur_none(self):
        assert _fmt_dur(None) == "—"

    def test_fmt_dur_sub_second(self):
        s = _fmt_dur(0.123)
        assert "ms" in s

    def test_fmt_dur_seconds(self):
        s = _fmt_dur(3.5)
        assert "s" in s

    def test_md_table(self):
        table = _md_table(["A", "B"], [["x", "y"], ["p", "q"]])
        assert "A" in table
        assert "x" in table
        assert "---" in table

    def test_section(self):
        sec = _section(2, "MySection", "body text")
        assert "## MySection" in sec
        assert "body text" in sec

    def test_bullet_list_empty(self):
        result = _bullet_list(())
        assert "_None._" in result

    def test_bullet_list_items(self):
        result = _bullet_list(("item1", "item2"))
        assert "item1" in result
        assert "item2" in result

    def test_bullet_list_custom_prefix(self):
        result = _bullet_list(("item",), prefix="* ")
        assert "* item" in result

"""
tests/test_workspace.py
========================
Unit and integration tests for ResearchWorkspace.

Coverage target: ≥ 95 % of quantlab_research.workspace
"""

from __future__ import annotations

import pytest

from quantlab_experiments.experiment import Experiment
from quantlab_experiments.status import ExperimentStatus

from quantlab_validation.validation_request import ValidationType
from quantlab_validation.validation_result import ValidationResult
from quantlab_validation.validation_status import ValidationStatus
from quantlab_validation.validation import Validation

from quantlab_research.exceptions import (
    ExperimentNotExecutedException,
    HypothesisNotFoundException,
    ReportGenerationException,
)
from quantlab_research.workspace import ResearchWorkspace


# ===========================================================================
# 1. create_hypothesis
# ===========================================================================


class TestCreateHypothesis:
    def test_returns_hypothesis_with_correct_fields(self, workspace):
        h = workspace.create_hypothesis(
            title="Test title",
            description="Some description",
            author="tester",
        )
        assert h.title == "Test title"
        assert h.description == "Some description"
        assert h.author == "tester"

    def test_hypothesis_stored_in_workspace(self, workspace):
        h = workspace.create_hypothesis(
            title="T", description="D", author="A"
        )
        assert workspace.get_hypothesis(h.id) is h

    def test_multiple_hypotheses_independent(self, workspace):
        h1 = workspace.create_hypothesis(title="H1", description="D1", author="A")
        h2 = workspace.create_hypothesis(title="H2", description="D2", author="B")
        assert h1.id != h2.id

    def test_optional_fields_default_empty(self, workspace):
        h = workspace.create_hypothesis(title="T", description="D", author="A")
        assert h.tags == ()
        assert h.assumptions == ()
        assert h.expected_outcomes == ()
        assert h.success_criteria == ()

    def test_optional_fields_passed_through(self, workspace):
        h = workspace.create_hypothesis(
            title="T",
            description="D",
            author="A",
            tags=["x"],
            assumptions=["assume"],
            expected_outcomes=["outcome"],
            success_criteria=["criterion"],
        )
        assert "x" in h.tags
        assert "assume" in h.assumptions
        assert "outcome" in h.expected_outcomes
        assert "criterion" in h.success_criteria

    def test_list_hypotheses_returns_all(self, workspace):
        workspace.create_hypothesis(title="H1", description="D", author="A")
        workspace.create_hypothesis(title="H2", description="D", author="B")
        hyps = workspace.list_hypotheses()
        assert len(hyps) == 2

    def test_get_hypothesis_not_found(self, workspace):
        with pytest.raises(HypothesisNotFoundException):
            workspace.get_hypothesis("nonexistent-id")


# ===========================================================================
# 2. create_experiment
# ===========================================================================


class TestCreateExperiment:
    def test_returns_registered_experiment(self, workspace, hypothesis):
        exp = workspace.create_experiment(
            hypothesis_id=hypothesis.id,
            name="EXP",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc",
        )
        # create_experiment returns the Experiment before registry.register() advances
        # it to REGISTERED; fetch from registry for the canonical status.
        registered = workspace.experiment_registry.get(exp.experiment_id)
        assert registered.status == ExperimentStatus.REGISTERED

    def test_unknown_hypothesis_raises(self, workspace):
        with pytest.raises(HypothesisNotFoundException):
            workspace.create_experiment(
                hypothesis_id="bad-id",
                name="EXP",
                description="desc",
                dataset_version="v1",
                configuration_version="cfg-1",
                git_commit="abc",
            )

    def test_parameters_stored(self, workspace, hypothesis):
        exp = workspace.create_experiment(
            hypothesis_id=hypothesis.id,
            name="EXP",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc",
            parameters={"alpha": 0.05},
        )
        assert exp.parameters["alpha"] == 0.05

    def test_feature_versions_stored(self, workspace, hypothesis):
        exp = workspace.create_experiment(
            hypothesis_id=hypothesis.id,
            name="EXP",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc",
            feature_versions={"sma_20": "v1.0"},
        )
        assert exp.feature_versions["sma_20"] == "v1.0"

    def test_random_seed_stored(self, workspace, hypothesis):
        exp = workspace.create_experiment(
            hypothesis_id=hypothesis.id,
            name="EXP",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc",
            random_seed=99,
        )
        assert exp.random_seed == 99

    def test_experiment_in_registry(self, workspace, hypothesis):
        exp = workspace.create_experiment(
            hypothesis_id=hypothesis.id,
            name="EXP",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc",
        )
        fetched = workspace.experiment_registry.get(exp.experiment_id)
        assert fetched.experiment_id == exp.experiment_id


# ===========================================================================
# 3. execute_experiment
# ===========================================================================


class TestExecuteExperiment:
    def test_returns_completed_result(self, workspace, experiment):
        result = workspace.execute_experiment(
            experiment.experiment_id,
            lambda exp: {"sharpe_ratio": 1.42},
        )
        assert result.status == ExperimentStatus.COMPLETED
        assert result.metrics["sharpe_ratio"] == pytest.approx(1.42)

    def test_failed_experiment_result(self, workspace, experiment):
        def boom(exp):
            raise RuntimeError("Boom!")

        result = workspace.execute_experiment(experiment.experiment_id, boom)
        assert result.status == ExperimentStatus.FAILED
        assert len(result.errors) > 0

    def test_result_cached_after_execution(self, workspace, experiment):
        workspace.execute_experiment(
            experiment.experiment_id,
            lambda exp: {"metric": 0.5},
        )
        cached = workspace.get_experiment_result(experiment.experiment_id)
        assert cached is not None
        assert cached.metrics["metric"] == pytest.approx(0.5)

    def test_no_result_before_execution(self, workspace, experiment):
        result = workspace.get_experiment_result(experiment.experiment_id)
        assert result is None

    def test_notes_attached_to_result(self, workspace, experiment):
        result = workspace.execute_experiment(
            experiment.experiment_id,
            lambda exp: {},
            notes=["researcher note"],
        )
        assert "researcher note" in result.notes

    def test_empty_metrics_allowed(self, workspace, experiment):
        result = workspace.execute_experiment(
            experiment.experiment_id,
            lambda exp: {},
        )
        assert result.status == ExperimentStatus.COMPLETED
        assert result.metrics == {}


# ===========================================================================
# 4. store_evidence
# ===========================================================================


class TestStoreEvidence:
    def test_evidence_persisted_to_store(self, workspace, executed_experiment):
        experiment, result = executed_experiment
        evidence = workspace.store_evidence(experiment.experiment_id, result)
        loaded = workspace.evidence_store.load(evidence.evidence_id)
        assert loaded.evidence_id == evidence.evidence_id

    def test_evidence_metrics_match_result(self, workspace, executed_experiment):
        experiment, result = executed_experiment
        evidence = workspace.store_evidence(experiment.experiment_id, result)
        assert evidence.metrics == result.metrics

    def test_evidence_tags_stored(self, workspace, executed_experiment):
        experiment, result = executed_experiment
        evidence = workspace.store_evidence(
            experiment.experiment_id, result, tags=["prod", "sma"]
        )
        assert "prod" in evidence.tags
        assert "sma" in evidence.tags

    def test_evidence_notes_stored(self, workspace, executed_experiment):
        experiment, result = executed_experiment
        evidence = workspace.store_evidence(
            experiment.experiment_id, result, notes="Baseline run"
        )
        assert evidence.notes == "Baseline run"

    def test_evidence_artifacts_stored(self, workspace, executed_experiment):
        experiment, result = executed_experiment
        evidence = workspace.store_evidence(
            experiment.experiment_id, result, artifacts={"chart": "/tmp/chart.png"}
        )
        assert evidence.artifacts["chart"] == "/tmp/chart.png"

    def test_raises_if_not_executed(self, workspace, experiment):
        from datetime import UTC, datetime
        from quantlab_experiments.result import ExperimentResult

        # result from a different experiment, not cached in workspace
        fake_result = ExperimentResult(
            experiment_id=experiment.experiment_id,
            status=ExperimentStatus.COMPLETED,
            start_time=datetime.now(tz=UTC),
        )
        with pytest.raises(ExperimentNotExecutedException):
            workspace.store_evidence(experiment.experiment_id, fake_result)

    def test_hypothesis_id_propagated_to_evidence(self, workspace, hypothesis, executed_experiment):
        experiment, result = executed_experiment
        evidence = workspace.store_evidence(experiment.experiment_id, result)
        assert evidence.hypothesis_id == hypothesis.id

    def test_git_commit_propagated_to_evidence(self, workspace, executed_experiment):
        experiment, result = executed_experiment
        evidence = workspace.store_evidence(experiment.experiment_id, result)
        assert evidence.git_commit == experiment.git_commit


# ===========================================================================
# 5. run_validation
# ===========================================================================


class TestRunValidation:
    def test_returns_completed_validation(self, workspace, stored_evidence):
        experiment, result, evidence = stored_evidence
        validation = workspace.run_validation(
            experiment.experiment_id,
            evidence.evidence_id,
            ValidationType.WALK_FORWARD,
            requested_by="researcher@quantlab.io",
        )
        assert validation.is_complete
        assert validation.status == ValidationStatus.PASSED

    def test_custom_validation_fn_used(self, workspace, stored_evidence):
        experiment, result, evidence = stored_evidence

        def custom_fn(val: Validation) -> ValidationResult:
            return ValidationResult(
                validation_id=val.validation_id,
                overall_status=ValidationStatus.WARNING,
                confidence_score=0.75,
                warnings=("Low sample size.",),
                summary="Passed with warnings.",
            )

        validation = workspace.run_validation(
            experiment.experiment_id,
            evidence.evidence_id,
            ValidationType.CONFIDENCE,
            requested_by="researcher@quantlab.io",
            validation_fn=custom_fn,
        )
        assert validation.status == ValidationStatus.WARNING
        assert validation.result is not None
        assert validation.result.confidence_score == pytest.approx(0.75)

    def test_parameters_forwarded(self, workspace, stored_evidence):
        experiment, result, evidence = stored_evidence
        validation = workspace.run_validation(
            experiment.experiment_id,
            evidence.evidence_id,
            ValidationType.WALK_FORWARD,
            requested_by="researcher@quantlab.io",
            parameters={"window": 252, "step": 21},
        )
        assert validation.is_complete

    def test_validation_registered_in_registry(self, workspace, stored_evidence):
        experiment, result, evidence = stored_evidence
        validation = workspace.run_validation(
            experiment.experiment_id,
            evidence.evidence_id,
            ValidationType.TRAIN_TEST,
            requested_by="researcher@quantlab.io",
        )
        fetched = workspace.get_validation(validation.validation_id)
        assert fetched.validation_id == validation.validation_id

    def test_failed_validation_fn(self, workspace, stored_evidence):
        experiment, result, evidence = stored_evidence

        def fail_fn(val: Validation) -> ValidationResult:
            return ValidationResult(
                validation_id=val.validation_id,
                overall_status=ValidationStatus.FAILED,
                errors=("Sharpe below threshold.",),
            )

        validation = workspace.run_validation(
            experiment.experiment_id,
            evidence.evidence_id,
            ValidationType.BIAS_DETECTION,
            requested_by="researcher@quantlab.io",
            validation_fn=fail_fn,
        )
        assert validation.status == ValidationStatus.FAILED

    def test_started_at_set(self, workspace, stored_evidence):
        experiment, result, evidence = stored_evidence
        validation = workspace.run_validation(
            experiment.experiment_id,
            evidence.evidence_id,
            ValidationType.CUSTOM,
            requested_by="researcher@quantlab.io",
        )
        assert validation.started_at is not None

    def test_completed_at_set(self, workspace, stored_evidence):
        experiment, result, evidence = stored_evidence
        validation = workspace.run_validation(
            experiment.experiment_id,
            evidence.evidence_id,
            ValidationType.CUSTOM,
            requested_by="researcher@quantlab.io",
        )
        assert validation.completed_at is not None


# ===========================================================================
# 6. generate_report
# ===========================================================================


class TestGenerateReport:
    def test_returns_research_report(self, workspace, full_workflow):
        report, *_ = full_workflow
        from quantlab_research.report import ResearchReport
        assert isinstance(report, ResearchReport)

    def test_report_contains_hypothesis(self, workspace, full_workflow):
        report, hypothesis, *_ = full_workflow
        assert report.hypothesis.id == hypothesis.id
        assert report.hypothesis.title == hypothesis.title

    def test_report_contains_experiment(self, workspace, full_workflow):
        report, hypothesis, experiment, *_ = full_workflow
        assert report.experiment.experiment_id == experiment.experiment_id

    def test_report_contains_evidence_summary(self, workspace, full_workflow):
        report, hypothesis, experiment, result, evidence, *_ = full_workflow
        assert report.evidence_summary.evidence_id == evidence.evidence_id

    def test_report_contains_validation_summary(self, workspace, full_workflow):
        report, hypothesis, experiment, result, evidence, validation = full_workflow
        assert report.validation_summary.validation_id == validation.validation_id

    def test_conclusions_included(self, workspace, full_workflow):
        report, *_ = full_workflow
        assert "Hypothesis is supported by the evidence." in report.conclusions

    def test_warnings_included(self, workspace, full_workflow):
        report, *_ = full_workflow
        assert "Limited 1-year dataset." in report.warnings

    def test_recommendations_included(self, workspace, full_workflow):
        report, *_ = full_workflow
        assert "Extend to 10-year window." in report.recommendations

    def test_report_id_unique(self, workspace, hypothesis, completed_validation):
        experiment, result, evidence, validation = completed_validation
        r1 = workspace.generate_report(
            hypothesis_id=hypothesis.id,
            experiment_id=experiment.experiment_id,
            evidence_id=evidence.evidence_id,
            validation_id=validation.validation_id,
        )
        r2 = workspace.generate_report(
            hypothesis_id=hypothesis.id,
            experiment_id=experiment.experiment_id,
            evidence_id=evidence.evidence_id,
            validation_id=validation.validation_id,
        )
        assert r1.report_id != r2.report_id

    def test_report_written_to_disk(self, workspace, hypothesis, completed_validation, tmp_path):
        experiment, result, evidence, validation = completed_validation
        out_path = str(tmp_path / "report.md")
        workspace.generate_report(
            hypothesis_id=hypothesis.id,
            experiment_id=experiment.experiment_id,
            evidence_id=evidence.evidence_id,
            validation_id=validation.validation_id,
            output_path=out_path,
        )
        import os
        assert os.path.isfile(out_path)
        with open(out_path, encoding="utf-8") as fh:
            content = fh.read()
        assert "Research Report" in content

    def test_unknown_hypothesis_raises(self, workspace, hypothesis, completed_validation):
        experiment, result, evidence, validation = completed_validation
        with pytest.raises(HypothesisNotFoundException):
            workspace.generate_report(
                hypothesis_id="bad-hyp-id",
                experiment_id=experiment.experiment_id,
                evidence_id=evidence.evidence_id,
                validation_id=validation.validation_id,
            )

    def test_unknown_experiment_raises(self, workspace, hypothesis, completed_validation):
        experiment, result, evidence, validation = completed_validation
        with pytest.raises(ReportGenerationException):
            workspace.generate_report(
                hypothesis_id=hypothesis.id,
                experiment_id="bad-exp-id",
                evidence_id=evidence.evidence_id,
                validation_id=validation.validation_id,
            )

    def test_unexecuted_experiment_raises(self, workspace, hypothesis, experiment):
        # experiment exists but no result cached
        with pytest.raises(ReportGenerationException):
            workspace.generate_report(
                hypothesis_id=hypothesis.id,
                experiment_id=experiment.experiment_id,
                evidence_id="dummy-ev",
                validation_id="dummy-val",
            )

    def test_unknown_evidence_raises(self, workspace, hypothesis, executed_experiment):
        experiment, result = executed_experiment
        with pytest.raises(ReportGenerationException):
            workspace.generate_report(
                hypothesis_id=hypothesis.id,
                experiment_id=experiment.experiment_id,
                evidence_id="bad-ev-id",
                validation_id="dummy-val",
            )

    def test_unknown_validation_raises(self, workspace, hypothesis, stored_evidence):
        experiment, result, evidence = stored_evidence
        with pytest.raises(ReportGenerationException):
            workspace.generate_report(
                hypothesis_id=hypothesis.id,
                experiment_id=experiment.experiment_id,
                evidence_id=evidence.evidence_id,
                validation_id="bad-val-id",
            )


# ===========================================================================
# 7. Properties and helpers
# ===========================================================================


class TestWorkspaceProperties:
    def test_dispatcher_property(self, workspace, dispatcher):
        assert workspace.dispatcher is dispatcher

    def test_experiment_registry_property(self, workspace):
        from quantlab_experiments.registry import ExperimentRegistry
        assert isinstance(workspace.experiment_registry, ExperimentRegistry)

    def test_validation_registry_property(self, workspace):
        from quantlab_validation.validation_registry import ValidationRegistry
        assert isinstance(workspace.validation_registry, ValidationRegistry)

    def test_evidence_store_property(self, workspace):
        from quantlab_evidence.store import EvidenceStore
        assert isinstance(workspace.evidence_store, EvidenceStore)

    def test_repr(self, workspace, hypothesis):
        r = repr(workspace)
        assert "ResearchWorkspace" in r

    def test_workspace_no_dispatcher(self, tmp_path):
        ws = ResearchWorkspace(str(tmp_path / "ev"))
        assert ws.dispatcher is not None

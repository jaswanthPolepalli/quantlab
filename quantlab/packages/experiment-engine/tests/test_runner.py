"""
Tests for quantlab_experiments.runner.
"""

from __future__ import annotations

import pytest

from quantlab_experiments.exceptions import (
    ExperimentAlreadyRunningException,
    ExperimentNotFoundException,
    InvalidExperimentException,
    InvalidStatusTransitionException,
)
from quantlab_experiments.experiment import Experiment
from quantlab_experiments.result import ExperimentResult
from quantlab_experiments.status import ExperimentStatus


class TestRunnerRun:
    def test_successful_run_returns_result(self, runner, registered_experiment, metrics_fn):
        result = runner.run(registered_experiment.experiment_id, metrics_fn)
        assert isinstance(result, ExperimentResult)
        assert result.succeeded is True
        assert result.status == ExperimentStatus.COMPLETED

    def test_successful_run_records_metrics(self, runner, registered_experiment, metrics_fn):
        result = runner.run(registered_experiment.experiment_id, metrics_fn)
        assert result.metrics["sharpe_ratio"] == pytest.approx(1.42)
        assert result.metrics["max_drawdown"] == pytest.approx(-0.08)

    def test_successful_run_has_duration(self, runner, registered_experiment, noop_fn):
        result = runner.run(registered_experiment.experiment_id, noop_fn)
        assert result.duration is not None
        assert result.duration >= 0.0

    def test_successful_run_has_artifact(self, runner, registered_experiment, noop_fn):
        result = runner.run(registered_experiment.experiment_id, noop_fn)
        assert len(result.artifacts) == 1
        artifact = result.artifacts[0]
        assert artifact.experiment_id == registered_experiment.experiment_id
        assert artifact.git_commit == registered_experiment.git_commit

    def test_successful_run_has_start_end_times(self, runner, registered_experiment, noop_fn):
        result = runner.run(registered_experiment.experiment_id, noop_fn)
        assert result.start_time is not None
        assert result.end_time is not None
        assert result.end_time >= result.start_time

    def test_failing_run_returns_failed_result(self, runner, registered_experiment, failing_fn):
        result = runner.run(registered_experiment.experiment_id, failing_fn)
        assert result.failed is True
        assert result.status == ExperimentStatus.FAILED
        assert len(result.errors) > 0
        assert "ValueError" in result.errors[0]

    def test_run_with_notes(self, runner, registered_experiment, noop_fn):
        result = runner.run(
            registered_experiment.experiment_id,
            noop_fn,
            notes=["Initial run.", "Baseline."],
        )
        assert "Initial run." in result.notes
        assert "Baseline." in result.notes

    def test_run_missing_experiment_raises(self, runner, noop_fn):
        with pytest.raises(ExperimentNotFoundException):
            runner.run("nonexistent-id", noop_fn)

    def test_run_already_running_raises(self, runner, registry, registered_experiment):
        """Simulate an already-RUNNING experiment in the registry."""
        running = registered_experiment.with_status(ExperimentStatus.QUEUED)
        running = running.with_status(ExperimentStatus.RUNNING)
        registry.update(running)
        with pytest.raises(ExperimentAlreadyRunningException):
            runner.run(registered_experiment.experiment_id, lambda e: {})

    def test_run_invalid_return_type_raises(self, runner, registered_experiment):
        with pytest.raises(Exception):
            runner.run(registered_experiment.experiment_id, lambda e: "not-a-dict")

    def test_experiment_ends_in_completed_registry(self, runner, registry, registered_experiment, noop_fn):
        runner.run(registered_experiment.experiment_id, noop_fn)
        stored = registry.get(registered_experiment.experiment_id)
        assert stored.status == ExperimentStatus.COMPLETED

    def test_experiment_ends_in_failed_registry(self, runner, registry, registered_experiment, failing_fn):
        runner.run(registered_experiment.experiment_id, failing_fn)
        stored = registry.get(registered_experiment.experiment_id)
        assert stored.status == ExperimentStatus.FAILED


class TestRunnerValidate:
    def test_valid_experiment_passes(self, runner, registered_experiment):
        # Should not raise
        runner.validate(registered_experiment)

    def test_blank_hypothesis_id_fails(self, runner, registered_experiment):
        invalid = registered_experiment.model_copy(update={"hypothesis_id": " "})
        with pytest.raises(InvalidExperimentException):
            runner.validate(invalid)

    def test_blank_dataset_version_fails(self, runner, registered_experiment):
        invalid = registered_experiment.model_copy(update={"dataset_version": " "})
        with pytest.raises(InvalidExperimentException):
            runner.validate(invalid)

    def test_blank_git_commit_fails(self, runner, registered_experiment):
        invalid = registered_experiment.model_copy(update={"git_commit": " "})
        with pytest.raises(InvalidExperimentException):
            runner.validate(invalid)

    def test_blank_configuration_version_fails(self, runner, registered_experiment):
        invalid = registered_experiment.model_copy(update={"configuration_version": " "})
        with pytest.raises(InvalidExperimentException):
            runner.validate(invalid)

    def test_terminal_status_fails_validation(self, runner, registered_experiment):
        completed = registered_experiment.with_status(ExperimentStatus.QUEUED)
        completed = completed.with_status(ExperimentStatus.RUNNING)
        completed = completed.with_status(ExperimentStatus.COMPLETED)
        with pytest.raises(InvalidExperimentException):
            runner.validate(completed)

    def test_running_status_fails_validation(self, runner, registered_experiment):
        running = registered_experiment.with_status(ExperimentStatus.QUEUED)
        running = running.with_status(ExperimentStatus.RUNNING)
        with pytest.raises(InvalidExperimentException):
            runner.validate(running)


class TestRunnerCancel:
    def test_cancel_registered(self, runner, registered_experiment):
        cancelled = runner.cancel(registered_experiment.experiment_id)
        assert cancelled.status == ExperimentStatus.CANCELLED

    def test_cancel_missing_raises(self, runner):
        with pytest.raises(ExperimentNotFoundException):
            runner.cancel("nonexistent-id")

    def test_cancel_completed_raises(self, runner, registry, registered_experiment, noop_fn):
        runner.run(registered_experiment.experiment_id, noop_fn)
        with pytest.raises(InvalidStatusTransitionException):
            runner.cancel(registered_experiment.experiment_id)

    def test_cancel_with_reason(self, runner, registry, registered_experiment, collected_events):
        runner.cancel(registered_experiment.experiment_id, reason="Out of time.")
        cancel_events = [e for e in collected_events if e.event_type == "experiment.cancelled"]
        assert len(cancel_events) == 1
        assert cancel_events[0].payload["reason"] == "Out of time."


class TestRunnerResume:
    def test_resume_cancelled_experiment(self, runner, registry, registered_experiment, noop_fn):
        runner.cancel(registered_experiment.experiment_id)
        cancelled = registry.get(registered_experiment.experiment_id)
        result = runner.resume(cancelled, noop_fn)
        assert result.succeeded is True

    def test_resume_preserves_parameters(self, runner, registry, registered_experiment, noop_fn):
        runner.cancel(registered_experiment.experiment_id)
        cancelled = registry.get(registered_experiment.experiment_id)
        result = runner.resume(cancelled, noop_fn)
        new_exp = registry.get(result.experiment_id)
        assert new_exp.parameters == registered_experiment.parameters

    def test_resume_non_cancelled_raises(self, runner, registered_experiment, noop_fn):
        with pytest.raises(InvalidExperimentException):
            runner.resume(registered_experiment, noop_fn)

    def test_resume_creates_new_id(self, runner, registry, registered_experiment, noop_fn):
        runner.cancel(registered_experiment.experiment_id)
        cancelled = registry.get(registered_experiment.experiment_id)
        result = runner.resume(cancelled, noop_fn)
        assert result.experiment_id != registered_experiment.experiment_id


class TestRunnerEvents:
    def test_started_event_published(self, runner, registered_experiment, noop_fn, collected_events):
        runner.run(registered_experiment.experiment_id, noop_fn)
        started = [e for e in collected_events if e.event_type == "experiment.started"]
        assert len(started) == 1

    def test_completed_event_published(self, runner, registered_experiment, noop_fn, collected_events):
        runner.run(registered_experiment.experiment_id, noop_fn)
        completed = [e for e in collected_events if e.event_type == "experiment.completed"]
        assert len(completed) == 1

    def test_failed_event_published(self, runner, registered_experiment, failing_fn, collected_events):
        runner.run(registered_experiment.experiment_id, failing_fn)
        failed = [e for e in collected_events if e.event_type == "experiment.failed"]
        assert len(failed) == 1

    def test_cancelled_event_published(self, runner, registered_experiment, collected_events):
        runner.cancel(registered_experiment.experiment_id)
        cancelled = [e for e in collected_events if e.event_type == "experiment.cancelled"]
        assert len(cancelled) == 1

    def test_started_event_metadata(self, runner, registered_experiment, noop_fn, collected_events):
        runner.run(registered_experiment.experiment_id, noop_fn)
        started = [e for e in collected_events if e.event_type == "experiment.started"][0]
        assert started.metadata["experiment_id"] == registered_experiment.experiment_id
        assert started.source == "quantlab.experiments.runner"

    def test_completed_event_has_metrics(self, runner, registered_experiment, metrics_fn, collected_events):
        runner.run(registered_experiment.experiment_id, metrics_fn)
        completed = [e for e in collected_events if e.event_type == "experiment.completed"][0]
        assert "metrics" in completed.payload
        assert "sharpe_ratio" in completed.payload["metrics"]

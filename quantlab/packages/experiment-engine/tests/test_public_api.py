"""
Tests for the quantlab_experiments public API surface (__init__.py).
"""

from __future__ import annotations

import pytest


class TestPublicAPIImports:
    def test_experiment_importable(self):
        from quantlab_experiments import Experiment
        assert Experiment is not None

    def test_hypothesis_importable(self):
        from quantlab_experiments import Hypothesis
        assert Hypothesis is not None

    def test_registry_importable(self):
        from quantlab_experiments import ExperimentRegistry
        assert ExperimentRegistry is not None

    def test_runner_importable(self):
        from quantlab_experiments import ExperimentRunner
        assert ExperimentRunner is not None

    def test_result_importable(self):
        from quantlab_experiments import ExperimentResult
        assert ExperimentResult is not None

    def test_artifact_importable(self):
        from quantlab_experiments import ExperimentArtifact
        assert ExperimentArtifact is not None

    def test_status_importable(self):
        from quantlab_experiments import ExperimentStatus
        assert ExperimentStatus is not None

    def test_generate_summary_importable(self):
        from quantlab_experiments import generate_summary
        assert callable(generate_summary)

    def test_summary_generator_importable(self):
        from quantlab_experiments import SummaryGenerator
        assert SummaryGenerator is not None

    def test_version_importable(self):
        from quantlab_experiments import __version__, __version_info__
        assert isinstance(__version__, str)
        assert isinstance(__version_info__, tuple)
        assert __version__ == "1.0.0"
        assert __version_info__ == (1, 0, 0)

    def test_all_exceptions_importable(self):
        from quantlab_experiments import (
            ArtifactException,
            ExperimentAlreadyExistsException,
            ExperimentAlreadyRunningException,
            ExperimentCancelledException,
            ExperimentEngineException,
            ExperimentNotFoundException,
            InvalidExperimentException,
            InvalidStatusTransitionException,
            RunnerException,
        )
        for exc_cls in [
            ArtifactException,
            ExperimentAlreadyExistsException,
            ExperimentAlreadyRunningException,
            ExperimentCancelledException,
            ExperimentEngineException,
            ExperimentNotFoundException,
            InvalidExperimentException,
            InvalidStatusTransitionException,
            RunnerException,
        ]:
            assert exc_cls is not None

    def test_status_helpers_importable(self):
        from quantlab_experiments import allowed_transitions, validate_transition
        assert callable(allowed_transitions)
        assert callable(validate_transition)

    def test_environment_metadata_importable(self):
        from quantlab_experiments import EnvironmentMetadata
        assert EnvironmentMetadata is not None


class TestEndToEndLifecycle:
    """Full lifecycle integration test via the public API."""

    def test_full_lifecycle(self):
        from kernel.events import EventDispatcher
        from quantlab_experiments import (
            Experiment,
            ExperimentRegistry,
            ExperimentRunner,
            ExperimentStatus,
            Hypothesis,
            generate_summary,
        )

        # Setup
        dispatcher = EventDispatcher()
        registry = ExperimentRegistry()
        runner = ExperimentRunner(registry, dispatcher)

        events = []
        dispatcher.subscribe("*", events.append)

        # Define hypothesis
        hypothesis = Hypothesis(
            title="End-to-End Test Hypothesis",
            description="Tests the full lifecycle from hypothesis to result.",
            author="integration-test",
            tags=["e2e", "lifecycle"],
            assumptions=["System works correctly."],
            expected_outcomes=["Lifecycle completes."],
            success_criteria=["Status is COMPLETED."],
        )

        # Define experiment
        experiment = Experiment(
            hypothesis_id=hypothesis.id,
            name="E2E-Lifecycle-Test",
            description="End-to-end lifecycle test.",
            dataset_version="v1.0",
            feature_versions={"f1": "1.0"},
            configuration_version="cfg-1.0",
            git_commit="deadbeef1234",
            parameters={"alpha": 0.01, "beta": 0.5},
            random_seed=123,
        )

        assert experiment.status == ExperimentStatus.CREATED

        # Register
        registered = registry.register(experiment)
        assert registered.status == ExperimentStatus.REGISTERED
        assert experiment.experiment_id in registry

        # Run
        def run_fn(exp: Experiment) -> dict:
            return {"return": 0.15, "sharpe": 1.8}

        result = runner.run(experiment.experiment_id, run_fn)

        # Verify result
        assert result.succeeded is True
        assert result.metrics["return"] == pytest.approx(0.15)
        assert len(result.artifacts) == 1

        # Verify final status in registry
        final_exp = registry.get(experiment.experiment_id)
        assert final_exp.status == ExperimentStatus.COMPLETED

        # Verify events
        event_types = {e.event_type for e in events}
        assert "experiment.started" in event_types
        assert "experiment.completed" in event_types

        # Generate summary
        md = generate_summary(experiment, result, hypothesis=hypothesis)
        assert "E2E-Lifecycle-Test" in md
        assert "COMPLETED" in md
        assert "End-to-End Test Hypothesis" in md

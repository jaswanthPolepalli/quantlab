"""
Unit tests – RP-001 Experiment registration and execution.
"""

from __future__ import annotations

import pytest

from quantlab_experiments import (
    ExperimentRegistry,
    ExperimentStatus,
    Hypothesis,
)
from quantlab_research import ResearchWorkspace


# ---------------------------------------------------------------------------
# Hypothesis registration
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestHypothesisRegistration:
    """Tests for creating and registering the RP-001 hypothesis."""

    def test_create_hypothesis_returns_hypothesis(self, workspace: ResearchWorkspace):
        h = workspace.create_hypothesis(
            title="Test SMA hypothesis",
            description="Does SMA crossover predict price direction?",
            author="test-researcher",
        )
        assert isinstance(h, Hypothesis)

    def test_hypothesis_has_uuid_id(self, workspace: ResearchWorkspace):
        h = workspace.create_hypothesis(
            title="Test H",
            description="Desc",
            author="author",
        )
        import uuid

        uuid.UUID(h.id)  # raises if invalid

    def test_hypothesis_title_stored(self, workspace: ResearchWorkspace):
        title = "SMA crossover title"
        h = workspace.create_hypothesis(title=title, description="d", author="a")
        assert h.title == title

    def test_hypothesis_tags_stored(self, workspace: ResearchWorkspace):
        h = workspace.create_hypothesis(
            title="t",
            description="d",
            author="a",
            tags=["sma", "rp-001"],
        )
        assert "sma" in h.tags
        assert "rp-001" in h.tags

    def test_hypothesis_success_criteria_stored(self, workspace: ResearchWorkspace):
        h = workspace.create_hypothesis(
            title="t",
            description="d",
            author="a",
            success_criteria=["Coverage ≥ 95%"],
        )
        assert "Coverage ≥ 95%" in h.success_criteria

    def test_hypothesis_assumptions_stored(self, workspace: ResearchWorkspace):
        h = workspace.create_hypothesis(
            title="t",
            description="d",
            author="a",
            assumptions=["No look-ahead bias"],
        )
        assert "No look-ahead bias" in h.assumptions

    def test_hypothesis_expected_outcomes_stored(self, workspace: ResearchWorkspace):
        h = workspace.create_hypothesis(
            title="t",
            description="d",
            author="a",
            expected_outcomes=["SMA computed without error"],
        )
        assert "SMA computed without error" in h.expected_outcomes

    def test_get_hypothesis_by_id(self, workspace: ResearchWorkspace):
        h = workspace.create_hypothesis(title="t", description="d", author="a")
        retrieved = workspace.get_hypothesis(h.id)
        assert retrieved.id == h.id

    def test_list_hypotheses_returns_created(self, workspace: ResearchWorkspace):
        h = workspace.create_hypothesis(title="t", description="d", author="a")
        all_hyps = workspace.list_hypotheses()
        assert any(x.id == h.id for x in all_hyps)


# ---------------------------------------------------------------------------
# Experiment creation and registration
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestExperimentRegistration:
    """Tests for creating and registering the RP-001 experiment."""

    def _make_hypothesis(self, workspace: ResearchWorkspace) -> str:
        h = workspace.create_hypothesis(title="t", description="d", author="a")
        return h.id

    def test_create_experiment_returns_experiment(self, workspace: ResearchWorkspace):
        from quantlab_experiments import Experiment

        hyp_id = self._make_hypothesis(workspace)
        exp = workspace.create_experiment(
            hypothesis_id=hyp_id,
            name="SMA-test",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc1234",
        )
        assert isinstance(exp, Experiment)

    def test_experiment_status_is_registered(self, workspace: ResearchWorkspace):
        hyp_id = self._make_hypothesis(workspace)
        exp = workspace.create_experiment(
            hypothesis_id=hyp_id,
            name="SMA-test",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc1234",
        )
        assert exp.status == ExperimentStatus.REGISTERED

    def test_experiment_parameters_stored(self, workspace: ResearchWorkspace):
        hyp_id = self._make_hypothesis(workspace)
        params = {"fast_window": 20, "slow_window": 50}
        exp = workspace.create_experiment(
            hypothesis_id=hyp_id,
            name="SMA-test",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc1234",
            parameters=params,
        )
        assert exp.parameters["fast_window"] == 20
        assert exp.parameters["slow_window"] == 50

    def test_experiment_feature_versions_stored(self, workspace: ResearchWorkspace):
        hyp_id = self._make_hypothesis(workspace)
        fv = {"sma_20": "1.0.0", "sma_50": "1.0.0"}
        exp = workspace.create_experiment(
            hypothesis_id=hyp_id,
            name="SMA-test",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc1234",
            feature_versions=fv,
        )
        assert exp.feature_versions["sma_20"] == "1.0.0"
        assert exp.feature_versions["sma_50"] == "1.0.0"

    def test_experiment_dataset_version_stored(self, workspace: ResearchWorkspace):
        hyp_id = self._make_hypothesis(workspace)
        exp = workspace.create_experiment(
            hypothesis_id=hyp_id,
            name="SMA-test",
            description="desc",
            dataset_version="ohlcv-sample-v1.0",
            configuration_version="cfg-1",
            git_commit="abc1234",
        )
        assert exp.dataset_version == "ohlcv-sample-v1.0"

    def test_experiment_git_commit_stored(self, workspace: ResearchWorkspace):
        hyp_id = self._make_hypothesis(workspace)
        exp = workspace.create_experiment(
            hypothesis_id=hyp_id,
            name="SMA-test",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="deadbeef",
        )
        assert exp.git_commit == "deadbeef"

    def test_experiment_is_in_registry(self, workspace: ResearchWorkspace):
        hyp_id = self._make_hypothesis(workspace)
        exp = workspace.create_experiment(
            hypothesis_id=hyp_id,
            name="SMA-test",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc1234",
        )
        assert exp.experiment_id in workspace.experiment_registry

    def test_experiment_random_seed_stored(self, workspace: ResearchWorkspace):
        hyp_id = self._make_hypothesis(workspace)
        exp = workspace.create_experiment(
            hypothesis_id=hyp_id,
            name="SMA-test",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc1234",
            random_seed=42,
        )
        assert exp.random_seed == 42


# ---------------------------------------------------------------------------
# Experiment execution
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestExperimentExecution:
    """Tests for executing the RP-001 experiment via ResearchWorkspace."""

    def _setup(self, workspace: ResearchWorkspace):
        h = workspace.create_hypothesis(title="t", description="d", author="a")
        exp = workspace.create_experiment(
            hypothesis_id=h.id,
            name="SMA-test",
            description="desc",
            dataset_version="v1",
            configuration_version="cfg-1",
            git_commit="abc1234",
        )
        return exp

    def test_execute_returns_result(self, workspace: ResearchWorkspace):
        from quantlab_experiments import ExperimentResult

        exp = self._setup(workspace)
        result = workspace.execute_experiment(exp.experiment_id, lambda e: {"metric": 1.0})
        assert isinstance(result, ExperimentResult)

    def test_execute_result_status_completed(self, workspace: ResearchWorkspace):
        exp = self._setup(workspace)
        result = workspace.execute_experiment(exp.experiment_id, lambda e: {"metric": 1.0})
        assert result.status == ExperimentStatus.COMPLETED

    def test_execute_captures_metrics(self, workspace: ResearchWorkspace):
        exp = self._setup(workspace)
        metrics = {"crossover_events": 5.0, "total_rows": 102.0}
        result = workspace.execute_experiment(exp.experiment_id, lambda e: metrics)
        assert result.metrics["crossover_events"] == 5.0
        assert result.metrics["total_rows"] == 102.0

    def test_execute_duration_set(self, workspace: ResearchWorkspace):
        exp = self._setup(workspace)
        result = workspace.execute_experiment(exp.experiment_id, lambda e: {})
        assert result.duration is not None
        assert result.duration >= 0.0

    def test_execute_start_time_set(self, workspace: ResearchWorkspace):
        exp = self._setup(workspace)
        result = workspace.execute_experiment(exp.experiment_id, lambda e: {})
        assert result.start_time is not None

    def test_execute_end_time_set(self, workspace: ResearchWorkspace):
        exp = self._setup(workspace)
        result = workspace.execute_experiment(exp.experiment_id, lambda e: {})
        assert result.end_time is not None

    def test_execute_failed_status_on_exception(self, workspace: ResearchWorkspace):
        exp = self._setup(workspace)

        def _failing(_):
            raise RuntimeError("simulated failure")

        result = workspace.execute_experiment(exp.experiment_id, _failing)
        assert result.status == ExperimentStatus.FAILED

    def test_get_experiment_result_after_execution(self, workspace: ResearchWorkspace):
        exp = self._setup(workspace)
        workspace.execute_experiment(exp.experiment_id, lambda e: {"m": 1.0})
        cached = workspace.get_experiment_result(exp.experiment_id)
        assert cached is not None
        assert cached.metrics["m"] == 1.0

    def test_experiment_registry_contains_completed_experiment(
        self, workspace: ResearchWorkspace
    ):
        exp = self._setup(workspace)
        workspace.execute_experiment(exp.experiment_id, lambda e: {})
        registered = workspace.experiment_registry.get(exp.experiment_id)
        assert registered.status == ExperimentStatus.COMPLETED

"""
Shared fixtures for the Experiment Engine test suite.
"""

from __future__ import annotations

import pytest

from kernel.events import EventDispatcher

from quantlab_experiments import (
    Experiment,
    ExperimentRegistry,
    ExperimentRunner,
    Hypothesis,
)


# ---------------------------------------------------------------------------
# Core fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def dispatcher() -> EventDispatcher:
    """A fresh EventDispatcher for each test."""
    return EventDispatcher()


@pytest.fixture()
def registry() -> ExperimentRegistry:
    """A fresh ExperimentRegistry for each test."""
    return ExperimentRegistry()


@pytest.fixture()
def runner(registry: ExperimentRegistry, dispatcher: EventDispatcher) -> ExperimentRunner:
    """A fresh ExperimentRunner for each test."""
    return ExperimentRunner(registry, dispatcher)


@pytest.fixture()
def hypothesis() -> Hypothesis:
    """A valid Hypothesis for use in tests."""
    return Hypothesis(
        title="Test Hypothesis: SMA Crossover",
        description="SMA 20/50 crossover outperforms buy-and-hold in trending markets.",
        author="test-researcher",
        tags=["sma", "crossover", "trending"],
        assumptions=["Markets trend in short windows.", "Transaction costs are negligible."],
        expected_outcomes=["Positive Sharpe ratio improvement."],
        success_criteria=["Sharpe ratio > 1.0", "Max drawdown < 15%"],
    )


@pytest.fixture()
def experiment(hypothesis: Hypothesis) -> Experiment:
    """A valid Experiment in CREATED state."""
    return Experiment(
        hypothesis_id=hypothesis.id,
        name="SMA-Crossover-v1",
        description="Controlled SMA crossover experiment.",
        dataset_version="v2.1",
        feature_versions={"sma_20": "1.0", "sma_50": "1.0"},
        configuration_version="cfg-1.0.0",
        git_commit="abc1234def5678",
        parameters={"window_fast": 20, "window_slow": 50},
        random_seed=42,
    )


@pytest.fixture()
def registered_experiment(registry: ExperimentRegistry, experiment: Experiment) -> Experiment:
    """An experiment already registered in the registry."""
    return registry.register(experiment)


@pytest.fixture()
def noop_fn():
    """An experiment function that returns empty metrics."""

    def _fn(exp: Experiment) -> dict:
        return {}

    return _fn


@pytest.fixture()
def metrics_fn():
    """An experiment function that returns standard metrics."""

    def _fn(exp: Experiment) -> dict:
        return {"sharpe_ratio": 1.42, "max_drawdown": -0.08, "total_return": 0.23}

    return _fn


@pytest.fixture()
def failing_fn():
    """An experiment function that raises an exception."""

    def _fn(exp: Experiment) -> dict:
        raise ValueError("Deliberate test failure.")

    return _fn


@pytest.fixture()
def collected_events(dispatcher: EventDispatcher) -> list:
    """Collect all published events during a test."""
    events = []
    dispatcher.subscribe("*", events.append)
    return events

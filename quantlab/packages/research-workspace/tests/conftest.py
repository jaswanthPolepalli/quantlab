"""
tests/conftest.py
===================
Shared fixtures for the research-workspace test suite.
"""

from __future__ import annotations

import pytest

from kernel.events import EventDispatcher

from quantlab_experiments.experiment import Experiment
from quantlab_experiments.hypothesis import Hypothesis
from quantlab_experiments.result import ExperimentResult
from quantlab_experiments.status import ExperimentStatus

from quantlab_validation.validation import Validation
from quantlab_validation.validation_request import ValidationType
from quantlab_validation.validation_result import ValidationResult
from quantlab_validation.validation_status import ValidationStatus

from quantlab_research.workspace import ResearchWorkspace


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _default_fn(exp: Experiment) -> dict:
    """Default experiment function returning fixed metrics."""
    return {"sharpe_ratio": 1.42, "max_drawdown": -0.08}


def _failing_fn(exp: Experiment) -> dict:
    """Experiment function that raises an exception."""
    raise ValueError("Simulated experiment failure")


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def dispatcher() -> EventDispatcher:
    return EventDispatcher()


@pytest.fixture()
def workspace(tmp_path, dispatcher) -> ResearchWorkspace:
    """A fresh ResearchWorkspace backed by a temp directory."""
    return ResearchWorkspace(
        str(tmp_path / "evidence"),
        dispatcher=dispatcher,
    )


@pytest.fixture()
def hypothesis(workspace) -> Hypothesis:
    return workspace.create_hypothesis(
        title="SMA crossover outperforms buy-and-hold",
        description="Test whether a 20/50 SMA crossover strategy beats buy-and-hold on SPY.",
        author="researcher@quantlab.io",
        tags=["sma", "crossover"],
        assumptions=["Markets are semi-efficient"],
        expected_outcomes=["Sharpe > 1.0"],
        success_criteria=["Sharpe ratio >= 1.0"],
    )


@pytest.fixture()
def experiment(workspace, hypothesis) -> Experiment:
    exp = workspace.create_experiment(
        hypothesis_id=hypothesis.id,
        name="SMA-Crossover-v1",
        description="Controlled SMA crossover experiment on SPY daily data.",
        dataset_version="SPY-daily-v2",
        configuration_version="cfg-1.0",
        git_commit="abc1234",
        parameters={"fast_window": 20, "slow_window": 50},
        random_seed=42,
    )
    return workspace.experiment_registry.get(exp.experiment_id)


@pytest.fixture()
def executed_experiment(workspace, experiment):
    """Returns (experiment, result) after executing the default fn."""
    result = workspace.execute_experiment(experiment.experiment_id, _default_fn)
    return experiment, result


@pytest.fixture()
def stored_evidence(workspace, executed_experiment):
    """Returns (experiment, result, evidence) after storing evidence."""
    experiment, result = executed_experiment
    evidence = workspace.store_evidence(
        experiment.experiment_id,
        result,
        notes="Baseline run",
        tags=["production"],
    )
    return experiment, result, evidence


@pytest.fixture()
def completed_validation(workspace, stored_evidence):
    """Returns (experiment, result, evidence, validation) after full validation."""
    experiment, result, evidence = stored_evidence
    validation = workspace.run_validation(
        experiment.experiment_id,
        evidence.evidence_id,
        ValidationType.WALK_FORWARD,
        requested_by="researcher@quantlab.io",
        parameters={"window": 252},
    )
    return experiment, result, evidence, validation


@pytest.fixture()
def full_workflow(workspace, hypothesis, completed_validation):
    """Returns a fully generated report along with all artefacts."""
    experiment, result, evidence, validation = completed_validation
    report = workspace.generate_report(
        hypothesis_id=hypothesis.id,
        experiment_id=experiment.experiment_id,
        evidence_id=evidence.evidence_id,
        validation_id=validation.validation_id,
        conclusions=["Hypothesis is supported by the evidence."],
        warnings=["Limited 1-year dataset."],
        recommendations=["Extend to 10-year window."],
    )
    return report, hypothesis, experiment, result, evidence, validation

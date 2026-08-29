"""
quantlab_experiments
=====================
QuantLab Experiment Engine – public API surface.

This package provides the scientific core of the QuantLab research
platform: infrastructure to define, register, execute, record, reproduce,
and evaluate research experiments with complete traceability.

Quick start
-----------
::

    from quantlab_experiments import (
        Experiment,
        ExperimentRegistry,
        ExperimentRunner,
        Hypothesis,
        generate_summary,
    )
    from kernel.events import EventDispatcher

    dispatcher = EventDispatcher()
    registry = ExperimentRegistry()
    runner = ExperimentRunner(registry, dispatcher)

    hypothesis = Hypothesis(
        title="SMA crossover outperforms buy-and-hold",
        description="Test whether a 20/50 SMA crossover strategy...",
        author="researcher@quantlab.io",
    )

    experiment = Experiment(
        hypothesis_id=hypothesis.id,
        name="SMA-Crossover-v1",
        description="Controlled experiment for SMA crossover.",
        dataset_version="v2.1",
        configuration_version="cfg-1.0",
        git_commit="abc1234",
    )
    registry.register(experiment)

    def run_experiment(exp):
        return {"sharpe_ratio": 1.42, "max_drawdown": -0.08}

    result = runner.run(experiment.experiment_id, run_experiment)
    print(generate_summary(experiment, result, hypothesis=hypothesis))

See ``README.md`` for full documentation and architecture details.
"""

from __future__ import annotations

from quantlab_experiments.artifacts import ExperimentArtifact
from quantlab_experiments.exceptions import (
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
from quantlab_experiments.experiment import Experiment
from quantlab_experiments.hypothesis import Hypothesis
from quantlab_experiments.metadata import EnvironmentMetadata
from quantlab_experiments.registry import ExperimentRegistry
from quantlab_experiments.result import ExperimentResult
from quantlab_experiments.runner import ExperimentRunner
from quantlab_experiments.status import (
    ExperimentStatus,
    allowed_transitions,
    validate_transition,
)
from quantlab_experiments.summary import SummaryGenerator, generate_summary
from quantlab_experiments.version import __version__, __version_info__

__all__ = [
    # Artifacts
    "ExperimentArtifact",
    # Exceptions
    "ArtifactException",
    "ExperimentAlreadyExistsException",
    "ExperimentAlreadyRunningException",
    "ExperimentCancelledException",
    "ExperimentEngineException",
    "ExperimentNotFoundException",
    "InvalidExperimentException",
    "InvalidStatusTransitionException",
    "RunnerException",
    # Core domain
    "Experiment",
    "Hypothesis",
    # Metadata
    "EnvironmentMetadata",
    # Registry
    "ExperimentRegistry",
    # Result
    "ExperimentResult",
    # Runner
    "ExperimentRunner",
    # Status
    "ExperimentStatus",
    "allowed_transitions",
    "validate_transition",
    # Summary
    "SummaryGenerator",
    "generate_summary",
    # Version
    "__version__",
    "__version_info__",
]

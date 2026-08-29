"""
quantlab_experiments.artifacts
================================
Artifact recording for experiments.

An ExperimentArtifact is an immutable, automatically assembled record of
everything required to reproduce an experiment run: code version, data
versions, environment, parameters, and timing.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field

from quantlab_experiments.experiment import Experiment
from quantlab_experiments.metadata import EnvironmentMetadata


class ExperimentArtifact(BaseModel):
    """Complete reproducibility record for one experiment execution.

    Automatically captures:
    - Configuration version
    - Dataset version
    - Feature versions
    - Git commit hash
    - Execution timestamp
    - Parameters
    - Execution duration (seconds)
    - Environment (Python version, platform)

    Attributes
    ----------
    experiment_id:
        ID of the experiment this artifact belongs to.
    hypothesis_id:
        ID of the hypothesis under test.
    configuration_version:
        Pinned configuration version.
    dataset_version:
        Pinned dataset version.
    feature_versions:
        Mapping of feature name → version.
    git_commit:
        Git commit hash at definition time.
    parameters:
        Experiment parameters dict.
    random_seed:
        RNG seed used.
    execution_timestamp:
        UTC timestamp when the experiment started.
    execution_duration_seconds:
        Wall-clock duration in seconds (None if not yet complete).
    environment:
        Captured execution environment metadata.
    extra:
        Any additional metadata recorded by the runner or user code.
    """

    model_config = {"frozen": True}

    experiment_id: str
    hypothesis_id: str
    configuration_version: str
    dataset_version: str
    feature_versions: dict[str, str]
    git_commit: str
    parameters: dict[str, Any]
    random_seed: int
    execution_timestamp: datetime
    execution_duration_seconds: float | None = None
    environment: EnvironmentMetadata
    extra: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def from_experiment(
        cls,
        experiment: Experiment,
        *,
        execution_timestamp: datetime | None = None,
        execution_duration_seconds: float | None = None,
        extra: dict[str, Any] | None = None,
    ) -> "ExperimentArtifact":
        """Construct an artifact from an :class:`~quantlab_experiments.experiment.Experiment`.

        Parameters
        ----------
        experiment:
            The experiment being executed.
        execution_timestamp:
            When the execution started.  Defaults to now (UTC).
        execution_duration_seconds:
            Elapsed seconds for the run.  ``None`` if not yet complete.
        extra:
            Optional additional metadata to record.
        """
        return cls(
            experiment_id=experiment.experiment_id,
            hypothesis_id=experiment.hypothesis_id,
            configuration_version=experiment.configuration_version,
            dataset_version=experiment.dataset_version,
            feature_versions=dict(experiment.feature_versions),
            git_commit=experiment.git_commit,
            parameters=dict(experiment.parameters),
            random_seed=experiment.random_seed,
            execution_timestamp=execution_timestamp or datetime.now(tz=UTC),
            execution_duration_seconds=execution_duration_seconds,
            environment=EnvironmentMetadata.capture(),
            extra=extra or {},
        )

    def with_duration(self, duration_seconds: float) -> "ExperimentArtifact":
        """Return a new artifact with execution_duration_seconds set."""
        return self.model_copy(update={"execution_duration_seconds": duration_seconds})

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        data = self.model_dump()
        data["execution_timestamp"] = self.execution_timestamp.isoformat()
        data["environment"] = self.environment.to_dict()
        return data

    def __repr__(self) -> str:
        return (
            f"ExperimentArtifact(experiment_id={self.experiment_id!r}, "
            f"git_commit={self.git_commit!r}, "
            f"duration={self.execution_duration_seconds}s)"
        )

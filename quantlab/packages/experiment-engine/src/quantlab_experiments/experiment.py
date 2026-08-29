"""
quantlab_experiments.experiment
================================
Experiment domain model.

An Experiment is a concrete, reproducible research execution bound to a
Hypothesis.  Every field that affects reproducibility is captured at
definition time.  The model is immutable after creation; status updates
are handled externally by the Runner and returned as new instances.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from quantlab_experiments.status import ExperimentStatus


class Experiment(BaseModel):
    """Immutable, typed representation of a research experiment.

    Attributes
    ----------
    experiment_id:
        Globally unique identifier (UUID v4 string).
    hypothesis_id:
        ID of the :class:`~quantlab_experiments.hypothesis.Hypothesis` being tested.
    name:
        Short, human-readable experiment name (max 200 characters).
    description:
        Full narrative description of the experiment.
    dataset_version:
        Pinned version identifier of the dataset used.
    feature_versions:
        Mapping of feature name → version identifier.
    configuration_version:
        Version string of the configuration snapshot used.
    git_commit:
        Git commit hash of the codebase at the time of experiment definition.
    parameters:
        Arbitrary key/value pairs parameterising the experiment.
    random_seed:
        Seed for all random number generators to ensure reproducibility.
    created_at:
        UTC timestamp when the experiment was defined.
    status:
        Current lifecycle status.
    """

    model_config = {"frozen": True}

    experiment_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    hypothesis_id: str = Field(min_length=1)
    name: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    dataset_version: str = Field(min_length=1)
    feature_versions: dict[str, str] = Field(default_factory=dict)
    configuration_version: str = Field(min_length=1)
    git_commit: str = Field(min_length=1)
    parameters: dict[str, Any] = Field(default_factory=dict)
    random_seed: int = Field(default=42, ge=0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    status: ExperimentStatus = Field(default=ExperimentStatus.CREATED)

    @field_validator("created_at")
    @classmethod
    def _require_aware_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("created_at must be timezone-aware (UTC).")
        return value

    def with_status(self, status: ExperimentStatus) -> "Experiment":
        """Return a new Experiment with the given status (immutable update)."""
        return self.model_copy(update={"status": status})

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        data = self.model_dump()
        data["created_at"] = self.created_at.isoformat()
        data["status"] = self.status.value
        return data

    def __repr__(self) -> str:
        return (
            f"Experiment(experiment_id={self.experiment_id!r}, name={self.name!r}, "
            f"status={self.status.value!r})"
        )

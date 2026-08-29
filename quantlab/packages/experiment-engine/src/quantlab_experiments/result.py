"""
quantlab_experiments.result
============================
ExperimentResult domain model.

Captures the complete outcome of an experiment execution including
timing, metrics, artifacts, warnings, errors, and notes.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field, model_validator

from quantlab_experiments.artifacts import ExperimentArtifact
from quantlab_experiments.status import ExperimentStatus


class ExperimentResult(BaseModel):
    """Immutable record of an experiment's execution outcome.

    Attributes
    ----------
    experiment_id:
        ID of the experiment that produced this result.
    status:
        Final lifecycle status after execution.
    start_time:
        UTC timestamp when execution began.
    end_time:
        UTC timestamp when execution finished (None if not yet complete).
    duration:
        Wall-clock execution time in seconds (None if not yet complete).
    metrics:
        Mapping of metric name → numeric value captured during execution.
    artifacts:
        List of :class:`~quantlab_experiments.artifacts.ExperimentArtifact`
        records produced during the run.
    notes:
        Free-form researcher notes recorded during execution.
    warnings:
        Non-fatal issues observed during execution.
    errors:
        Error messages captured when execution failed.
    """

    model_config = {"frozen": True}

    experiment_id: str
    status: ExperimentStatus
    start_time: datetime
    end_time: datetime | None = None
    duration: float | None = None
    metrics: dict[str, float] = Field(default_factory=dict)
    artifacts: tuple[ExperimentArtifact, ...] = Field(default_factory=tuple)
    notes: tuple[str, ...] = Field(default_factory=tuple)
    warnings: tuple[str, ...] = Field(default_factory=tuple)
    errors: tuple[str, ...] = Field(default_factory=tuple)

    @model_validator(mode="after")
    def _validate_times(self) -> "ExperimentResult":
        if self.start_time.tzinfo is None:
            raise ValueError("start_time must be timezone-aware (UTC).")
        if self.end_time is not None and self.end_time.tzinfo is None:
            raise ValueError("end_time must be timezone-aware (UTC).")
        if self.end_time is not None and self.end_time < self.start_time:
            raise ValueError("end_time must not precede start_time.")
        return self

    @property
    def succeeded(self) -> bool:
        """True when status is COMPLETED."""
        return self.status == ExperimentStatus.COMPLETED

    @property
    def failed(self) -> bool:
        """True when status is FAILED."""
        return self.status == ExperimentStatus.FAILED

    def with_completion(
        self,
        *,
        status: ExperimentStatus,
        end_time: datetime | None = None,
        metrics: dict[str, float] | None = None,
        notes: list[str] | None = None,
        warnings: list[str] | None = None,
        errors: list[str] | None = None,
        artifact: ExperimentArtifact | None = None,
    ) -> "ExperimentResult":
        """Return a new ExperimentResult with completion data merged in."""
        resolved_end = end_time or datetime.now(tz=UTC)
        duration = (resolved_end - self.start_time).total_seconds()
        merged_artifacts = self.artifacts + ((artifact,) if artifact is not None else ())
        return self.model_copy(
            update={
                "status": status,
                "end_time": resolved_end,
                "duration": duration,
                "metrics": {**self.metrics, **(metrics or {})},
                "notes": self.notes + tuple(notes or []),
                "warnings": self.warnings + tuple(warnings or []),
                "errors": self.errors + tuple(errors or []),
                "artifacts": merged_artifacts,
            }
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        return {
            "experiment_id": self.experiment_id,
            "status": self.status.value,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration": self.duration,
            "metrics": dict(self.metrics),
            "artifacts": [a.to_dict() for a in self.artifacts],
            "notes": list(self.notes),
            "warnings": list(self.warnings),
            "errors": list(self.errors),
        }

    def __repr__(self) -> str:
        return (
            f"ExperimentResult(experiment_id={self.experiment_id!r}, "
            f"status={self.status.value!r}, duration={self.duration}s)"
        )

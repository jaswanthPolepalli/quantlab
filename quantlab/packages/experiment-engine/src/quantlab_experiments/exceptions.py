"""
quantlab_experiments.exceptions
================================
All domain exceptions for the Experiment Engine.

Hierarchy
---------
ExperimentEngineException
├── ExperimentAlreadyExistsException
├── ExperimentNotFoundException
├── InvalidExperimentException
├── InvalidStatusTransitionException
├── RunnerException
│   ├── ExperimentAlreadyRunningException
│   └── ExperimentCancelledException
└── ArtifactException
"""

from __future__ import annotations


class ExperimentEngineException(Exception):
    """Base exception for all Experiment Engine errors."""

    def __init__(self, message: str, *, experiment_id: str | None = None) -> None:
        super().__init__(message)
        self.experiment_id = experiment_id
        self.message = message

    def __str__(self) -> str:
        if self.experiment_id:
            return f"[experiment_id={self.experiment_id}] {self.message}"
        return self.message


class ExperimentAlreadyExistsException(ExperimentEngineException):
    """Raised when attempting to register an experiment with a duplicate ID."""

    def __init__(self, experiment_id: str) -> None:
        super().__init__(
            f"Experiment already registered: {experiment_id!r}",
            experiment_id=experiment_id,
        )


class ExperimentNotFoundException(ExperimentEngineException):
    """Raised when a requested experiment is not found in the registry."""

    def __init__(self, experiment_id: str) -> None:
        super().__init__(
            f"Experiment not found: {experiment_id!r}",
            experiment_id=experiment_id,
        )


class InvalidExperimentException(ExperimentEngineException):
    """Raised when an experiment definition fails validation."""

    def __init__(self, message: str, *, experiment_id: str | None = None) -> None:
        super().__init__(message, experiment_id=experiment_id)


class InvalidStatusTransitionException(ExperimentEngineException):
    """Raised when an illegal status transition is attempted."""

    def __init__(self, from_status: str, to_status: str, experiment_id: str) -> None:
        super().__init__(
            f"Illegal status transition {from_status!r} → {to_status!r}",
            experiment_id=experiment_id,
        )
        self.from_status = from_status
        self.to_status = to_status


class RunnerException(ExperimentEngineException):
    """Base exception for experiment runner errors."""


class ExperimentAlreadyRunningException(RunnerException):
    """Raised when attempting to start an experiment that is already running."""

    def __init__(self, experiment_id: str) -> None:
        super().__init__(
            f"Experiment is already running: {experiment_id!r}",
            experiment_id=experiment_id,
        )


class ExperimentCancelledException(RunnerException):
    """Raised when an experiment is cancelled before completion."""

    def __init__(self, experiment_id: str) -> None:
        super().__init__(
            f"Experiment was cancelled: {experiment_id!r}",
            experiment_id=experiment_id,
        )


class ArtifactException(ExperimentEngineException):
    """Raised when artifact recording encounters an error."""

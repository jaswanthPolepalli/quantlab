"""
quantlab_research.exceptions
==============================
Research Workspace exception hierarchy.

All exceptions are subtypes of :class:`ResearchWorkspaceException` so
callers can catch the entire package in one clause.
"""

from __future__ import annotations


class ResearchWorkspaceException(Exception):
    """Base exception for all Research Workspace errors."""


class HypothesisNotFoundException(ResearchWorkspaceException):
    """Raised when a hypothesis ID is not found in the workspace."""

    def __init__(self, hypothesis_id: str) -> None:
        super().__init__(f"Hypothesis not found: {hypothesis_id!r}")
        self.hypothesis_id = hypothesis_id


class ExperimentNotExecutedException(ResearchWorkspaceException):
    """Raised when attempting to store evidence for an unexecuted experiment."""

    def __init__(self, experiment_id: str) -> None:
        super().__init__(
            f"Experiment {experiment_id!r} has not been executed yet. "
            "Call execute_experiment() before store_evidence()."
        )
        self.experiment_id = experiment_id


class ReportGenerationException(ResearchWorkspaceException):
    """Raised when report generation fails."""

    def __init__(self, reason: str) -> None:
        super().__init__(f"Report generation failed: {reason}")
        self.reason = reason


class WorkspaceConfigurationException(ResearchWorkspaceException):
    """Raised for invalid workspace configuration."""


__all__ = [
    "ResearchWorkspaceException",
    "HypothesisNotFoundException",
    "ExperimentNotExecutedException",
    "ReportGenerationException",
    "WorkspaceConfigurationException",
]

"""
quantlab_experiments.status
============================
Experiment lifecycle status enumeration and transition validation.

Valid status transitions
------------------------
CREATED     → REGISTERED
REGISTERED  → QUEUED, CANCELLED
QUEUED      → RUNNING, CANCELLED
RUNNING     → COMPLETED, FAILED, CANCELLED
COMPLETED   → (terminal)
FAILED      → (terminal)
CANCELLED   → (terminal)
"""

from __future__ import annotations

from enum import StrEnum

from quantlab_experiments.exceptions import InvalidStatusTransitionException


class ExperimentStatus(StrEnum):
    """All possible lifecycle states of an experiment."""

    CREATED = "CREATED"
    REGISTERED = "REGISTERED"
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

    @property
    def is_terminal(self) -> bool:
        """Return True if this status is a terminal state."""
        return self in _TERMINAL_STATES

    @property
    def is_active(self) -> bool:
        """Return True if this status represents an active (non-terminal) state."""
        return not self.is_terminal


# ---------------------------------------------------------------------------
# Transition table: allowed successor states for each status
# ---------------------------------------------------------------------------

_TRANSITIONS: dict[ExperimentStatus, frozenset[ExperimentStatus]] = {
    ExperimentStatus.CREATED: frozenset({ExperimentStatus.REGISTERED}),
    ExperimentStatus.REGISTERED: frozenset({ExperimentStatus.QUEUED, ExperimentStatus.CANCELLED}),
    ExperimentStatus.QUEUED: frozenset({ExperimentStatus.RUNNING, ExperimentStatus.CANCELLED}),
    ExperimentStatus.RUNNING: frozenset(
        {
            ExperimentStatus.COMPLETED,
            ExperimentStatus.FAILED,
            ExperimentStatus.CANCELLED,
        }
    ),
    ExperimentStatus.COMPLETED: frozenset(),
    ExperimentStatus.FAILED: frozenset(),
    ExperimentStatus.CANCELLED: frozenset(),
}

_TERMINAL_STATES: frozenset[ExperimentStatus] = frozenset(
    {ExperimentStatus.COMPLETED, ExperimentStatus.FAILED, ExperimentStatus.CANCELLED}
)


def validate_transition(
    current: ExperimentStatus,
    target: ExperimentStatus,
    experiment_id: str,
) -> None:
    """Assert that transitioning from *current* to *target* is allowed.

    Raises
    ------
    InvalidStatusTransitionException
        If the transition is not permitted.
    """
    allowed = _TRANSITIONS.get(current, frozenset())
    if target not in allowed:
        raise InvalidStatusTransitionException(
            from_status=current.value,
            to_status=target.value,
            experiment_id=experiment_id,
        )


def allowed_transitions(status: ExperimentStatus) -> frozenset[ExperimentStatus]:
    """Return the set of statuses reachable from *status*."""
    return _TRANSITIONS.get(status, frozenset())

"""
quantlab_validation.validation_status
======================================
Validation lifecycle status enumeration and transition validation.

Valid status transitions
------------------------
CREATED    → QUEUED, CANCELLED
QUEUED     → RUNNING, CANCELLED
RUNNING    → PASSED, FAILED, WARNING, CANCELLED
PASSED     → (terminal)
FAILED     → (terminal)
WARNING    → (terminal)
CANCELLED  → (terminal)
"""

from __future__ import annotations

from enum import StrEnum

from quantlab_validation.exceptions import InvalidValidationTransitionException


class ValidationStatus(StrEnum):
    """All possible lifecycle states of a validation."""

    CREATED = "CREATED"
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    PASSED = "PASSED"
    FAILED = "FAILED"
    WARNING = "WARNING"
    CANCELLED = "CANCELLED"

    @property
    def is_terminal(self) -> bool:
        """Return True if this status is a terminal (non-progressable) state."""
        return self in _TERMINAL_STATES

    @property
    def is_active(self) -> bool:
        """Return True if this status represents an active, non-terminal state."""
        return not self.is_terminal

    @property
    def is_successful(self) -> bool:
        """Return True if this status represents a passing outcome."""
        return self in {ValidationStatus.PASSED, ValidationStatus.WARNING}


# ---------------------------------------------------------------------------
# Transition table
# ---------------------------------------------------------------------------

_TRANSITIONS: dict[ValidationStatus, frozenset[ValidationStatus]] = {
    ValidationStatus.CREATED: frozenset({ValidationStatus.QUEUED, ValidationStatus.CANCELLED}),
    ValidationStatus.QUEUED: frozenset({ValidationStatus.RUNNING, ValidationStatus.CANCELLED}),
    ValidationStatus.RUNNING: frozenset(
        {
            ValidationStatus.PASSED,
            ValidationStatus.FAILED,
            ValidationStatus.WARNING,
            ValidationStatus.CANCELLED,
        }
    ),
    ValidationStatus.PASSED: frozenset(),
    ValidationStatus.FAILED: frozenset(),
    ValidationStatus.WARNING: frozenset(),
    ValidationStatus.CANCELLED: frozenset(),
}

_TERMINAL_STATES: frozenset[ValidationStatus] = frozenset(
    {
        ValidationStatus.PASSED,
        ValidationStatus.FAILED,
        ValidationStatus.WARNING,
        ValidationStatus.CANCELLED,
    }
)


def validate_status_transition(
    current: ValidationStatus,
    target: ValidationStatus,
    validation_id: str,
) -> None:
    """Assert that transitioning from *current* to *target* is permitted.

    Raises
    ------
    InvalidValidationTransitionException
        If the transition is not in the allowed set.
    """
    allowed = _TRANSITIONS.get(current, frozenset())
    if target not in allowed:
        raise InvalidValidationTransitionException(
            from_status=current.value,
            to_status=target.value,
            validation_id=validation_id,
        )


def allowed_transitions(status: ValidationStatus) -> frozenset[ValidationStatus]:
    """Return the set of statuses reachable from *status*.

    Parameters
    ----------
    status:
        The current status.

    Returns
    -------
    frozenset[ValidationStatus]
        All permitted next states.  Empty for terminal statuses.
    """
    return _TRANSITIONS.get(status, frozenset())

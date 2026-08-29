"""
Tests for quantlab_experiments.status.
"""

from __future__ import annotations

import pytest

from quantlab_experiments.exceptions import InvalidStatusTransitionException
from quantlab_experiments.status import (
    ExperimentStatus,
    allowed_transitions,
    validate_transition,
)


class TestExperimentStatus:
    def test_all_statuses_exist(self):
        statuses = [s.value for s in ExperimentStatus]
        assert "CREATED" in statuses
        assert "REGISTERED" in statuses
        assert "QUEUED" in statuses
        assert "RUNNING" in statuses
        assert "COMPLETED" in statuses
        assert "FAILED" in statuses
        assert "CANCELLED" in statuses

    def test_terminal_statuses(self):
        assert ExperimentStatus.COMPLETED.is_terminal is True
        assert ExperimentStatus.FAILED.is_terminal is True
        assert ExperimentStatus.CANCELLED.is_terminal is True

    def test_active_statuses(self):
        assert ExperimentStatus.CREATED.is_active is True
        assert ExperimentStatus.REGISTERED.is_active is True
        assert ExperimentStatus.QUEUED.is_active is True
        assert ExperimentStatus.RUNNING.is_active is True

    def test_completed_not_active(self):
        assert ExperimentStatus.COMPLETED.is_active is False

    def test_str_enum(self):
        assert str(ExperimentStatus.CREATED) == "CREATED"
        assert ExperimentStatus("CREATED") == ExperimentStatus.CREATED


class TestValidateTransition:
    def test_created_to_registered(self):
        validate_transition(ExperimentStatus.CREATED, ExperimentStatus.REGISTERED, "eid")

    def test_registered_to_queued(self):
        validate_transition(ExperimentStatus.REGISTERED, ExperimentStatus.QUEUED, "eid")

    def test_registered_to_cancelled(self):
        validate_transition(ExperimentStatus.REGISTERED, ExperimentStatus.CANCELLED, "eid")

    def test_queued_to_running(self):
        validate_transition(ExperimentStatus.QUEUED, ExperimentStatus.RUNNING, "eid")

    def test_queued_to_cancelled(self):
        validate_transition(ExperimentStatus.QUEUED, ExperimentStatus.CANCELLED, "eid")

    def test_running_to_completed(self):
        validate_transition(ExperimentStatus.RUNNING, ExperimentStatus.COMPLETED, "eid")

    def test_running_to_failed(self):
        validate_transition(ExperimentStatus.RUNNING, ExperimentStatus.FAILED, "eid")

    def test_running_to_cancelled(self):
        validate_transition(ExperimentStatus.RUNNING, ExperimentStatus.CANCELLED, "eid")

    def test_completed_is_terminal(self):
        with pytest.raises(InvalidStatusTransitionException):
            validate_transition(ExperimentStatus.COMPLETED, ExperimentStatus.RUNNING, "eid")

    def test_failed_is_terminal(self):
        with pytest.raises(InvalidStatusTransitionException):
            validate_transition(ExperimentStatus.FAILED, ExperimentStatus.COMPLETED, "eid")

    def test_cancelled_is_terminal(self):
        with pytest.raises(InvalidStatusTransitionException):
            validate_transition(ExperimentStatus.CANCELLED, ExperimentStatus.RUNNING, "eid")

    def test_invalid_transition_created_to_running(self):
        with pytest.raises(InvalidStatusTransitionException) as exc_info:
            validate_transition(ExperimentStatus.CREATED, ExperimentStatus.RUNNING, "eid-123")
        assert "eid-123" in str(exc_info.value)
        assert exc_info.value.from_status == "CREATED"
        assert exc_info.value.to_status == "RUNNING"

    def test_invalid_transition_registered_to_completed(self):
        with pytest.raises(InvalidStatusTransitionException):
            validate_transition(ExperimentStatus.REGISTERED, ExperimentStatus.COMPLETED, "eid")


class TestAllowedTransitions:
    def test_created_allows_registered(self):
        allowed = allowed_transitions(ExperimentStatus.CREATED)
        assert ExperimentStatus.REGISTERED in allowed

    def test_completed_has_no_transitions(self):
        allowed = allowed_transitions(ExperimentStatus.COMPLETED)
        assert len(allowed) == 0

    def test_running_allows_three_targets(self):
        allowed = allowed_transitions(ExperimentStatus.RUNNING)
        assert ExperimentStatus.COMPLETED in allowed
        assert ExperimentStatus.FAILED in allowed
        assert ExperimentStatus.CANCELLED in allowed

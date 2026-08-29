"""
Tests for quantlab_validation.validation_status
"""

from __future__ import annotations

import pytest

from quantlab_validation.exceptions import InvalidValidationTransitionException
from quantlab_validation.validation_status import (
    ValidationStatus,
    allowed_transitions,
    validate_status_transition,
)


class TestValidationStatusEnum:
    def test_all_statuses_exist(self) -> None:
        expected = {"CREATED", "QUEUED", "RUNNING", "PASSED", "FAILED", "WARNING", "CANCELLED"}
        actual = {s.value for s in ValidationStatus}
        assert actual == expected

    def test_str_enum_values(self) -> None:
        assert ValidationStatus.CREATED == "CREATED"
        assert ValidationStatus.PASSED == "PASSED"

    def test_terminal_states(self) -> None:
        terminals = {
            ValidationStatus.PASSED,
            ValidationStatus.FAILED,
            ValidationStatus.WARNING,
            ValidationStatus.CANCELLED,
        }
        for s in ValidationStatus:
            assert s.is_terminal == (s in terminals)

    def test_active_states(self) -> None:
        active = {ValidationStatus.CREATED, ValidationStatus.QUEUED, ValidationStatus.RUNNING}
        for s in ValidationStatus:
            assert s.is_active == (s in active)

    def test_successful_states(self) -> None:
        assert ValidationStatus.PASSED.is_successful is True
        assert ValidationStatus.WARNING.is_successful is True
        assert ValidationStatus.FAILED.is_successful is False
        assert ValidationStatus.CANCELLED.is_successful is False
        assert ValidationStatus.RUNNING.is_successful is False


class TestAllowedTransitions:
    def test_created_transitions(self) -> None:
        allowed = allowed_transitions(ValidationStatus.CREATED)
        assert ValidationStatus.QUEUED in allowed
        assert ValidationStatus.CANCELLED in allowed
        assert ValidationStatus.RUNNING not in allowed

    def test_queued_transitions(self) -> None:
        allowed = allowed_transitions(ValidationStatus.QUEUED)
        assert ValidationStatus.RUNNING in allowed
        assert ValidationStatus.CANCELLED in allowed
        assert ValidationStatus.PASSED not in allowed

    def test_running_transitions(self) -> None:
        allowed = allowed_transitions(ValidationStatus.RUNNING)
        assert ValidationStatus.PASSED in allowed
        assert ValidationStatus.FAILED in allowed
        assert ValidationStatus.WARNING in allowed
        assert ValidationStatus.CANCELLED in allowed

    def test_terminal_states_have_no_transitions(self) -> None:
        for terminal in [
            ValidationStatus.PASSED,
            ValidationStatus.FAILED,
            ValidationStatus.WARNING,
            ValidationStatus.CANCELLED,
        ]:
            assert allowed_transitions(terminal) == frozenset()

    def test_returns_frozenset(self) -> None:
        result = allowed_transitions(ValidationStatus.CREATED)
        assert isinstance(result, frozenset)


class TestValidateStatusTransition:
    def test_valid_created_to_queued(self) -> None:
        validate_status_transition(ValidationStatus.CREATED, ValidationStatus.QUEUED, "val-001")

    def test_valid_queued_to_running(self) -> None:
        validate_status_transition(ValidationStatus.QUEUED, ValidationStatus.RUNNING, "val-001")

    def test_valid_running_to_passed(self) -> None:
        validate_status_transition(ValidationStatus.RUNNING, ValidationStatus.PASSED, "val-001")

    def test_valid_running_to_failed(self) -> None:
        validate_status_transition(ValidationStatus.RUNNING, ValidationStatus.FAILED, "val-001")

    def test_valid_running_to_warning(self) -> None:
        validate_status_transition(ValidationStatus.RUNNING, ValidationStatus.WARNING, "val-001")

    def test_valid_running_to_cancelled(self) -> None:
        validate_status_transition(ValidationStatus.RUNNING, ValidationStatus.CANCELLED, "val-001")

    def test_valid_created_to_cancelled(self) -> None:
        validate_status_transition(ValidationStatus.CREATED, ValidationStatus.CANCELLED, "val-001")

    def test_valid_queued_to_cancelled(self) -> None:
        validate_status_transition(ValidationStatus.QUEUED, ValidationStatus.CANCELLED, "val-001")

    def test_invalid_created_to_running(self) -> None:
        with pytest.raises(InvalidValidationTransitionException) as exc_info:
            validate_status_transition(
                ValidationStatus.CREATED, ValidationStatus.RUNNING, "val-001"
            )
        assert exc_info.value.from_status == "CREATED"
        assert exc_info.value.to_status == "RUNNING"

    def test_invalid_passed_to_anything(self) -> None:
        for target in ValidationStatus:
            with pytest.raises(InvalidValidationTransitionException):
                validate_status_transition(ValidationStatus.PASSED, target, "val-001")

    def test_invalid_failed_to_anything(self) -> None:
        for target in ValidationStatus:
            with pytest.raises(InvalidValidationTransitionException):
                validate_status_transition(ValidationStatus.FAILED, target, "val-001")

    def test_invalid_cancelled_to_anything(self) -> None:
        for target in ValidationStatus:
            with pytest.raises(InvalidValidationTransitionException):
                validate_status_transition(ValidationStatus.CANCELLED, target, "val-001")

    def test_exception_carries_validation_id(self) -> None:
        with pytest.raises(InvalidValidationTransitionException) as exc_info:
            validate_status_transition(ValidationStatus.PASSED, ValidationStatus.RUNNING, "val-xyz")
        assert exc_info.value.validation_id == "val-xyz"

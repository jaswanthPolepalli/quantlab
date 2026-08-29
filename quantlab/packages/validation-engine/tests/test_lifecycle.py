"""
Tests for the full Validation lifecycle – from CREATED through to terminal states.

These tests exercise the complete state machine and verify that domain
objects wire together correctly through the lifecycle without any
statistical logic.
"""

from __future__ import annotations

from datetime import timedelta

import pytest

from quantlab_validation.exceptions import (
    InvalidValidationTransitionException,
    ValidationAlreadyExistsException,
)
from quantlab_validation.validation import Validation
from quantlab_validation.validation_metadata import ValidationMetadata
from quantlab_validation.validation_registry import ValidationRegistry
from quantlab_validation.validation_request import ValidationRequest, ValidationType
from quantlab_validation.validation_result import ValidationResult
from quantlab_validation.validation_status import ValidationStatus, validate_status_transition


def _build_request(
    validation_type: ValidationType = ValidationType.WALK_FORWARD,
) -> ValidationRequest:
    return ValidationRequest(
        experiment_id="exp-lifecycle-001",
        evidence_id="evi-lifecycle-001",
        validation_type=validation_type,
        requested_by="researcher@quantlab.io",
        parameters={"window": 252},
    )


def _build_validation(req: ValidationRequest) -> Validation:
    return Validation(
        request_id=req.request_id,
        experiment_id=req.experiment_id,
        evidence_id=req.evidence_id,
        validation_type=req.validation_type,
    )


class TestCreatedToQueued:
    def test_transition(self) -> None:
        req = _build_request()
        v = _build_validation(req)
        assert v.status == ValidationStatus.CREATED
        validate_status_transition(v.status, ValidationStatus.QUEUED, v.validation_id)
        queued = v.with_status(ValidationStatus.QUEUED)
        assert queued.status == ValidationStatus.QUEUED

    def test_invalid_created_to_passed(self) -> None:
        req = _build_request()
        v = _build_validation(req)
        with pytest.raises(InvalidValidationTransitionException):
            validate_status_transition(v.status, ValidationStatus.PASSED, v.validation_id)


class TestQueuedToRunning:
    def test_transition(self) -> None:
        req = _build_request()
        v = _build_validation(req).with_status(ValidationStatus.QUEUED)
        validate_status_transition(v.status, ValidationStatus.RUNNING, v.validation_id)
        running = v.with_started()
        assert running.status == ValidationStatus.RUNNING
        assert running.started_at is not None

    def test_invalid_queued_to_failed(self) -> None:
        req = _build_request()
        v = _build_validation(req).with_status(ValidationStatus.QUEUED)
        with pytest.raises(InvalidValidationTransitionException):
            validate_status_transition(v.status, ValidationStatus.FAILED, v.validation_id)


class TestRunningToPassed:
    def test_full_pass_path(self) -> None:
        req = _build_request()
        v = _build_validation(req)

        queued = v.with_status(ValidationStatus.QUEUED)
        running = queued.with_started()

        result = ValidationResult(
            validation_id=v.validation_id,
            overall_status=ValidationStatus.PASSED,
            confidence_score=0.95,
            metrics={"sharpe": 1.8},
            summary="Passed walk-forward.",
        )
        completed = running.with_completed(result)

        assert completed.status == ValidationStatus.PASSED
        assert completed.result is not None
        assert completed.result.confidence_score == pytest.approx(0.95)
        assert completed.completed_at is not None
        assert completed.is_complete is True
        assert completed.passed is True

    def test_full_fail_path(self) -> None:
        req = _build_request()
        v = _build_validation(req)
        running = v.with_status(ValidationStatus.QUEUED).with_started()
        result = ValidationResult(
            validation_id=v.validation_id,
            overall_status=ValidationStatus.FAILED,
            errors=("Not enough data",),
            summary="Insufficient coverage.",
        )
        completed = running.with_completed(result)
        assert completed.status == ValidationStatus.FAILED
        assert completed.passed is False
        assert completed.is_complete is True

    def test_full_warning_path(self) -> None:
        req = _build_request()
        v = _build_validation(req)
        running = v.with_status(ValidationStatus.QUEUED).with_started()
        result = ValidationResult(
            validation_id=v.validation_id,
            overall_status=ValidationStatus.WARNING,
            warnings=("Data gap at 2023-06-15",),
            confidence_score=0.75,
            summary="Passed with warnings.",
        )
        completed = running.with_completed(result)
        assert completed.status == ValidationStatus.WARNING
        assert completed.passed is True

    def test_cancellation_from_running(self) -> None:
        req = _build_request()
        v = _build_validation(req).with_status(ValidationStatus.QUEUED).with_started()
        validate_status_transition(v.status, ValidationStatus.CANCELLED, v.validation_id)
        cancelled = v.with_status(ValidationStatus.CANCELLED)
        assert cancelled.status == ValidationStatus.CANCELLED
        assert cancelled.is_complete is True


class TestWithMetadataInLifecycle:
    def test_metadata_attached_before_run(self) -> None:
        req = _build_request()
        v = _build_validation(req)
        meta = ValidationMetadata.capture(
            dataset_version="v2.0",
            configuration_version="cfg-2.0",
            git_commit="deadbeef",
            execution_environment="ci",
            duration=timedelta(minutes=5),
        )
        v_with_meta = v.with_metadata(meta)
        assert v_with_meta.metadata is not None
        assert v_with_meta.metadata.dataset_version == "v2.0"
        # original unchanged
        assert v.metadata is None


class TestRegistryLifecycleIntegration:
    def test_full_lifecycle_in_registry(self) -> None:
        registry = ValidationRegistry()
        req = _build_request()
        v = _build_validation(req)

        # Register
        registered = registry.register(v)
        assert registry.exists(registered.validation_id)

        # Move to QUEUED
        queued = registered.with_status(ValidationStatus.QUEUED)
        registry.update(queued)
        assert registry.get(registered.validation_id).status == ValidationStatus.QUEUED

        # Move to RUNNING
        running = queued.with_started()
        registry.update(running)
        assert registry.get(registered.validation_id).status == ValidationStatus.RUNNING

        # Complete with PASSED
        result = ValidationResult(
            validation_id=v.validation_id,
            overall_status=ValidationStatus.PASSED,
            confidence_score=0.98,
            summary="All checks passed.",
        )
        completed = running.with_completed(result)
        registry.update(completed)

        final = registry.get(registered.validation_id)
        assert final.status == ValidationStatus.PASSED
        assert final.result is not None
        assert final.result.confidence_score == pytest.approx(0.98)

    def test_duplicate_registration_prevented(self) -> None:
        registry = ValidationRegistry()
        req = _build_request()
        v = _build_validation(req)
        registry.register(v)
        with pytest.raises(ValidationAlreadyExistsException):
            registry.register(v)

    def test_delete_after_complete(self) -> None:
        registry = ValidationRegistry()
        req = _build_request()
        v = _build_validation(req)
        registry.register(v)
        result = ValidationResult(
            validation_id=v.validation_id,
            overall_status=ValidationStatus.FAILED,
        )
        completed = v.with_completed(result)
        registry.update(completed)
        registry.delete(v.validation_id)
        assert not registry.exists(v.validation_id)


class TestAllValidationTypes:
    @pytest.mark.parametrize("vtype", list(ValidationType))
    def test_each_validation_type_lifecycle(self, vtype: ValidationType) -> None:
        req = _build_request(validation_type=vtype)
        v = _build_validation(req)
        assert v.validation_type == vtype

        running = v.with_status(ValidationStatus.QUEUED).with_started()
        result = ValidationResult(
            validation_id=v.validation_id,
            overall_status=ValidationStatus.PASSED,
        )
        completed = running.with_completed(result)
        assert completed.passed is True

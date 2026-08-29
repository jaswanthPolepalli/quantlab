"""
Tests for quantlab_validation.validation (core lifecycle entity)
"""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from quantlab_validation.validation import Validation
from quantlab_validation.validation_metadata import ValidationMetadata
from quantlab_validation.validation_request import ValidationType
from quantlab_validation.validation_result import ValidationResult
from quantlab_validation.validation_status import ValidationStatus


class TestValidationConstruction:
    def test_defaults(self, validation: Validation) -> None:
        assert validation.status == ValidationStatus.CREATED
        assert validation.started_at is None
        assert validation.completed_at is None
        assert validation.metadata is None
        assert validation.result is None
        assert validation.validator_version == "1.0.0"
        assert validation.created_at.tzinfo is not None

    def test_auto_validation_id(self, validation_request: object) -> None:
        from quantlab_validation.validation_request import ValidationRequest, ValidationType

        vr = ValidationRequest(
            experiment_id="e1",
            evidence_id="ev1",
            validation_type=ValidationType.TRAIN_TEST,
            requested_by="user@q.io",
        )
        v1 = Validation(
            request_id=vr.request_id,
            experiment_id=vr.experiment_id,
            evidence_id=vr.evidence_id,
            validation_type=vr.validation_type,
        )
        v2 = Validation(
            request_id=vr.request_id,
            experiment_id=vr.experiment_id,
            evidence_id=vr.evidence_id,
            validation_type=vr.validation_type,
        )
        assert v1.validation_id != v2.validation_id

    def test_naive_created_at_rejected(self) -> None:
        with pytest.raises(ValidationError):
            Validation(
                request_id="req-001",
                experiment_id="e1",
                evidence_id="ev1",
                validation_type=ValidationType.CUSTOM,
                created_at=datetime(2024, 1, 1),  # naive
            )

    def test_naive_started_at_rejected(self) -> None:
        with pytest.raises(ValidationError):
            Validation(
                request_id="req-001",
                experiment_id="e1",
                evidence_id="ev1",
                validation_type=ValidationType.CUSTOM,
                started_at=datetime(2024, 1, 1),  # naive
            )

    def test_naive_completed_at_rejected(self) -> None:
        with pytest.raises(ValidationError):
            Validation(
                request_id="req-001",
                experiment_id="e1",
                evidence_id="ev1",
                validation_type=ValidationType.CUSTOM,
                completed_at=datetime(2024, 1, 1),  # naive
            )

    def test_empty_request_id_rejected(self) -> None:
        with pytest.raises(ValidationError):
            Validation(
                request_id="",
                experiment_id="e1",
                evidence_id="ev1",
                validation_type=ValidationType.CUSTOM,
            )

    def test_empty_experiment_id_rejected(self) -> None:
        with pytest.raises(ValidationError):
            Validation(
                request_id="req-001",
                experiment_id="",
                evidence_id="ev1",
                validation_type=ValidationType.CUSTOM,
            )


class TestValidationImmutability:
    def test_frozen_attribute(self, validation: Validation) -> None:
        with pytest.raises(ValidationError):
            validation.status = ValidationStatus.RUNNING  # type: ignore[misc]


class TestValidationWithStatus:
    def test_with_status_creates_new_instance(self, validation: Validation) -> None:
        queued = validation.with_status(ValidationStatus.QUEUED)
        assert queued.status == ValidationStatus.QUEUED
        assert queued is not validation
        assert validation.status == ValidationStatus.CREATED  # original unchanged

    def test_with_status_preserves_other_fields(self, validation: Validation) -> None:
        queued = validation.with_status(ValidationStatus.QUEUED)
        assert queued.validation_id == validation.validation_id
        assert queued.experiment_id == validation.experiment_id


class TestValidationWithStarted:
    def test_with_started_default_now(self, validation: Validation) -> None:
        running = validation.with_started()
        assert running.status == ValidationStatus.RUNNING
        assert running.started_at is not None
        assert running.started_at.tzinfo is not None

    def test_with_started_custom_ts(self, validation: Validation) -> None:
        ts = datetime(2024, 6, 1, 12, 0, 0, tzinfo=UTC)
        running = validation.with_started(started_at=ts)
        assert running.started_at == ts

    def test_with_started_original_unchanged(self, validation: Validation) -> None:
        validation.with_started()
        assert validation.status == ValidationStatus.CREATED
        assert validation.started_at is None


class TestValidationWithCompleted:
    def test_with_completed_passed(
        self, validation: Validation, passed_result: ValidationResult
    ) -> None:
        completed = validation.with_completed(passed_result)
        assert completed.status == ValidationStatus.PASSED
        assert completed.result == passed_result
        assert completed.completed_at is not None

    def test_with_completed_failed(
        self, validation: Validation, failed_result: ValidationResult
    ) -> None:
        completed = validation.with_completed(failed_result)
        assert completed.status == ValidationStatus.FAILED
        assert completed.result == failed_result

    def test_with_completed_custom_ts(
        self, validation: Validation, passed_result: ValidationResult
    ) -> None:
        ts = datetime(2024, 6, 1, 14, 0, 0, tzinfo=UTC)
        completed = validation.with_completed(passed_result, completed_at=ts)
        assert completed.completed_at == ts

    def test_original_unchanged_after_complete(
        self, validation: Validation, passed_result: ValidationResult
    ) -> None:
        validation.with_completed(passed_result)
        assert validation.result is None
        assert validation.completed_at is None


class TestValidationWithMetadata:
    def test_with_metadata(
        self, validation: Validation, validation_metadata: ValidationMetadata
    ) -> None:
        v = validation.with_metadata(validation_metadata)
        assert v.metadata == validation_metadata
        assert v is not validation
        assert validation.metadata is None


class TestValidationProperties:
    def test_is_complete_false_initially(self, validation: Validation) -> None:
        assert validation.is_complete is False

    def test_is_complete_true_after_terminal(
        self, validation: Validation, passed_result: ValidationResult
    ) -> None:
        completed = validation.with_completed(passed_result)
        assert completed.is_complete is True

    def test_is_running(self, validation: Validation) -> None:
        assert validation.is_running is False
        running = validation.with_started()
        assert running.is_running is True

    def test_passed_property(self, validation: Validation, passed_result: ValidationResult) -> None:
        completed = validation.with_completed(passed_result)
        assert completed.passed is True

    def test_passed_false_for_failed(
        self, validation: Validation, failed_result: ValidationResult
    ) -> None:
        completed = validation.with_completed(failed_result)
        assert completed.passed is False


class TestValidationSerialization:
    def test_to_dict_basic(self, validation: Validation) -> None:
        d = validation.to_dict()
        assert "validation_id" in d
        assert "request_id" in d
        assert "experiment_id" in d
        assert "evidence_id" in d
        assert "validation_type" in d
        assert "status" in d
        assert d["status"] == "CREATED"
        assert d["validation_type"] == "WALK_FORWARD"
        assert isinstance(d["created_at"], str)

    def test_to_dict_with_metadata(
        self, validation: Validation, validation_metadata: ValidationMetadata
    ) -> None:
        v = validation.with_metadata(validation_metadata)
        d = v.to_dict()
        assert isinstance(d["metadata"], dict)
        assert "dataset_version" in d["metadata"]

    def test_to_dict_with_result(
        self, validation: Validation, passed_result: ValidationResult
    ) -> None:
        completed = validation.with_completed(passed_result)
        d = completed.to_dict()
        assert isinstance(d["result"], dict)
        assert "overall_status" in d["result"]

    def test_to_dict_started_at_none(self, validation: Validation) -> None:
        d = validation.to_dict()
        assert d["started_at"] is None
        assert d["completed_at"] is None

    def test_to_dict_started_at_iso(self, validation: Validation) -> None:
        running = validation.with_started()
        d = running.to_dict()
        assert isinstance(d["started_at"], str)
        assert "T" in d["started_at"]

    def test_repr(self, validation: Validation) -> None:
        r = repr(validation)
        assert "Validation(" in r
        assert "CREATED" in r
        assert "WALK_FORWARD" in r

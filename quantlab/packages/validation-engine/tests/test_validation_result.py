"""
Tests for quantlab_validation.validation_result
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from quantlab_validation.validation_result import ValidationResult
from quantlab_validation.validation_status import ValidationStatus


class TestValidationResultConstruction:
    def test_passed_result(self, passed_result: ValidationResult) -> None:
        assert passed_result.overall_status == ValidationStatus.PASSED
        assert passed_result.confidence_score == pytest.approx(0.92)
        assert passed_result.passed is True
        assert passed_result.failed is False

    def test_failed_result(self, failed_result: ValidationResult) -> None:
        assert failed_result.overall_status == ValidationStatus.FAILED
        assert failed_result.passed is False
        assert failed_result.failed is True

    def test_warning_result(self, validation: object) -> None:
        from quantlab_validation.validation import Validation

        v = Validation(
            request_id="req-001",
            experiment_id="exp-001",
            evidence_id="evi-001",
            validation_type="WALK_FORWARD",
        )
        r = ValidationResult(
            validation_id=v.validation_id,
            overall_status=ValidationStatus.WARNING,
            warnings=("minor issue",),
        )
        assert r.overall_status == ValidationStatus.WARNING
        assert r.passed is True
        assert r.has_warnings is True

    def test_cancelled_result(self, validation: object) -> None:
        from quantlab_validation.validation import Validation

        v = Validation(
            request_id="req-001",
            experiment_id="exp-001",
            evidence_id="evi-001",
            validation_type="WALK_FORWARD",
        )
        r = ValidationResult(
            validation_id=v.validation_id,
            overall_status=ValidationStatus.CANCELLED,
        )
        assert r.passed is False
        assert r.has_warnings is False
        assert r.has_errors is False

    def test_auto_result_id(
        self, passed_result: ValidationResult, failed_result: ValidationResult
    ) -> None:
        assert passed_result.result_id != failed_result.result_id

    def test_defaults(self, validation: object) -> None:
        from quantlab_validation.validation import Validation

        v = Validation(
            request_id="req-001",
            experiment_id="exp-001",
            evidence_id="evi-001",
            validation_type="CUSTOM",
        )
        r = ValidationResult(
            validation_id=v.validation_id,
            overall_status=ValidationStatus.PASSED,
        )
        assert r.confidence_score is None
        assert r.warnings == ()
        assert r.errors == ()
        assert r.metrics == {}
        assert r.recommendations == ()
        assert r.artifacts == {}
        assert r.summary == ""


class TestValidationResultValidation:
    def test_non_terminal_status_rejected(self, validation: object) -> None:
        from quantlab_validation.validation import Validation

        v = Validation(
            request_id="req-001",
            experiment_id="exp-001",
            evidence_id="evi-001",
            validation_type="CUSTOM",
        )
        with pytest.raises(ValidationError):
            ValidationResult(
                validation_id=v.validation_id,
                overall_status=ValidationStatus.RUNNING,
            )

    def test_non_terminal_created_rejected(self, validation: object) -> None:
        from quantlab_validation.validation import Validation

        v = Validation(
            request_id="req-001",
            experiment_id="exp-001",
            evidence_id="evi-001",
            validation_type="CUSTOM",
        )
        with pytest.raises(ValidationError):
            ValidationResult(
                validation_id=v.validation_id,
                overall_status=ValidationStatus.CREATED,
            )

    def test_confidence_score_out_of_range_high(self, validation: object) -> None:
        from quantlab_validation.validation import Validation

        v = Validation(
            request_id="req-001",
            experiment_id="exp-001",
            evidence_id="evi-001",
            validation_type="CUSTOM",
        )
        with pytest.raises(ValidationError):
            ValidationResult(
                validation_id=v.validation_id,
                overall_status=ValidationStatus.PASSED,
                confidence_score=1.5,
            )

    def test_confidence_score_out_of_range_low(self, validation: object) -> None:
        from quantlab_validation.validation import Validation

        v = Validation(
            request_id="req-001",
            experiment_id="exp-001",
            evidence_id="evi-001",
            validation_type="CUSTOM",
        )
        with pytest.raises(ValidationError):
            ValidationResult(
                validation_id=v.validation_id,
                overall_status=ValidationStatus.PASSED,
                confidence_score=-0.1,
            )

    def test_empty_validation_id_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ValidationResult(
                validation_id="",
                overall_status=ValidationStatus.PASSED,
            )


class TestValidationResultImmutability:
    def test_frozen(self, passed_result: ValidationResult) -> None:
        with pytest.raises(ValidationError):
            passed_result.confidence_score = 0.5  # type: ignore[misc]


class TestValidationResultProperties:
    def test_has_warnings_true(self, passed_result: ValidationResult) -> None:
        assert passed_result.has_warnings is True

    def test_has_warnings_false(self, failed_result: ValidationResult) -> None:
        assert failed_result.has_warnings is False

    def test_has_errors_true(self, failed_result: ValidationResult) -> None:
        assert failed_result.has_errors is True

    def test_has_errors_false(self, passed_result: ValidationResult) -> None:
        assert passed_result.has_errors is False


class TestValidationResultSerialization:
    def test_to_dict_contains_all_fields(self, passed_result: ValidationResult) -> None:
        d = passed_result.to_dict()
        assert "result_id" in d
        assert "validation_id" in d
        assert "overall_status" in d
        assert "confidence_score" in d
        assert "warnings" in d
        assert "errors" in d
        assert "metrics" in d
        assert "recommendations" in d
        assert "artifacts" in d
        assert "summary" in d

    def test_to_dict_status_as_string(self, passed_result: ValidationResult) -> None:
        d = passed_result.to_dict()
        assert d["overall_status"] == "PASSED"

    def test_to_dict_tuples_as_lists(self, passed_result: ValidationResult) -> None:
        d = passed_result.to_dict()
        assert isinstance(d["warnings"], list)
        assert isinstance(d["errors"], list)
        assert isinstance(d["recommendations"], list)

    def test_repr(self, passed_result: ValidationResult) -> None:
        r = repr(passed_result)
        assert "ValidationResult" in r
        assert "PASSED" in r
        assert "0.92" in r

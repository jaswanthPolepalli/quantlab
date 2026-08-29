"""
Tests for quantlab_validation.validation_request
"""

from __future__ import annotations

from datetime import datetime

import pytest
from pydantic import ValidationError

from quantlab_validation.validation_request import ValidationRequest, ValidationType


class TestValidationType:
    def test_all_types_exist(self) -> None:
        expected = {
            "WALK_FORWARD",
            "TRAIN_TEST",
            "TIME_SERIES",
            "BIAS_DETECTION",
            "CONFIDENCE",
            "CUSTOM",
        }
        actual = {t.value for t in ValidationType}
        assert actual == expected

    def test_str_enum(self) -> None:
        assert ValidationType.WALK_FORWARD == "WALK_FORWARD"
        assert ValidationType.CUSTOM == "CUSTOM"


class TestValidationRequest:
    def test_defaults(self, validation_request: ValidationRequest) -> None:
        assert validation_request.experiment_id == "exp-fixture-001"
        assert validation_request.evidence_id == "evi-fixture-001"
        assert validation_request.validation_type == ValidationType.WALK_FORWARD
        assert validation_request.requested_by == "researcher@quantlab.io"
        assert isinstance(validation_request.request_id, str)
        assert validation_request.requested_at.tzinfo is not None

    def test_auto_request_id(self) -> None:
        r1 = ValidationRequest(
            experiment_id="e1",
            evidence_id="ev1",
            validation_type=ValidationType.TRAIN_TEST,
            requested_by="user@q.io",
        )
        r2 = ValidationRequest(
            experiment_id="e1",
            evidence_id="ev1",
            validation_type=ValidationType.TRAIN_TEST,
            requested_by="user@q.io",
        )
        assert r1.request_id != r2.request_id

    def test_parameters_default_empty(self) -> None:
        r = ValidationRequest(
            experiment_id="e1",
            evidence_id="ev1",
            validation_type=ValidationType.CONFIDENCE,
            requested_by="user@q.io",
        )
        assert r.parameters == {}

    def test_notes_default_empty(self) -> None:
        r = ValidationRequest(
            experiment_id="e1",
            evidence_id="ev1",
            validation_type=ValidationType.CONFIDENCE,
            requested_by="user@q.io",
        )
        assert r.notes == ""

    def test_immutability(self, validation_request: ValidationRequest) -> None:
        # Pydantic v2 frozen models raise ValidationError on attribute assignment
        with pytest.raises(ValidationError):
            validation_request.experiment_id = "mutated"  # type: ignore[misc]

    def test_frozen_attribute_assignment(self, validation_request: ValidationRequest) -> None:
        with pytest.raises(ValidationError):
            validation_request.requested_by = "hacker"  # type: ignore[misc]

    def test_naive_datetime_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ValidationRequest(
                experiment_id="e1",
                evidence_id="ev1",
                validation_type=ValidationType.CUSTOM,
                requested_by="user@q.io",
                requested_at=datetime(2024, 1, 1),  # naive
            )

    def test_empty_experiment_id_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ValidationRequest(
                experiment_id="",
                evidence_id="ev1",
                validation_type=ValidationType.WALK_FORWARD,
                requested_by="user@q.io",
            )

    def test_empty_evidence_id_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ValidationRequest(
                experiment_id="e1",
                evidence_id="",
                validation_type=ValidationType.WALK_FORWARD,
                requested_by="user@q.io",
            )

    def test_empty_requested_by_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ValidationRequest(
                experiment_id="e1",
                evidence_id="ev1",
                validation_type=ValidationType.WALK_FORWARD,
                requested_by="",
            )

    def test_to_dict(self, validation_request: ValidationRequest) -> None:
        d = validation_request.to_dict()
        assert isinstance(d, dict)
        assert d["experiment_id"] == "exp-fixture-001"
        assert d["validation_type"] == "WALK_FORWARD"
        assert isinstance(d["requested_at"], str)
        assert "T" in d["requested_at"]  # ISO format

    def test_repr(self, validation_request: ValidationRequest) -> None:
        r = repr(validation_request)
        assert "ValidationRequest" in r
        assert "WALK_FORWARD" in r

    def test_all_validation_types(self) -> None:
        for vt in ValidationType:
            r = ValidationRequest(
                experiment_id="e1",
                evidence_id="ev1",
                validation_type=vt,
                requested_by="user@q.io",
            )
            assert r.validation_type == vt

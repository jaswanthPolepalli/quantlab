"""
Coverage supplement for lines not hit by primary tests.

Targets:
- validation.py lines 81, 88, 95 (aware datetime validators with valid tz)
- validation_request.py line 78 (__repr__ body)
- validation_registry.py lines 203-204 (search elif equality branch)
"""

from __future__ import annotations

from datetime import UTC, datetime

from quantlab_validation.validation import Validation
from quantlab_validation.validation_registry import ValidationRegistry
from quantlab_validation.validation_request import ValidationType
from quantlab_validation.validation_status import ValidationStatus


def _make_val(**kwargs: object) -> Validation:
    base: dict[str, object] = {
        "request_id": "req-cover",
        "experiment_id": "exp-cover",
        "evidence_id": "evi-cover",
        "validation_type": ValidationType.CUSTOM,
    }
    base.update(kwargs)
    return Validation(**base)  # type: ignore[arg-type]


class TestValidationAwareDatetimeValidators:
    """Lines 81, 88, 95 – validators that return value when tzinfo is set."""

    def test_started_at_aware_accepted(self) -> None:
        ts = datetime(2024, 6, 1, 12, 0, 0, tzinfo=UTC)
        v = _make_val(started_at=ts)
        assert v.started_at == ts

    def test_completed_at_aware_accepted(self) -> None:
        ts = datetime(2024, 6, 1, 13, 0, 0, tzinfo=UTC)
        v = _make_val(completed_at=ts)
        assert v.completed_at == ts

    def test_both_aware_accepted(self) -> None:
        s = datetime(2024, 6, 1, 12, 0, 0, tzinfo=UTC)
        c = datetime(2024, 6, 1, 13, 0, 0, tzinfo=UTC)
        v = _make_val(started_at=s, completed_at=c)
        assert v.started_at == s
        assert v.completed_at == c


class TestValidationRequestRepr:
    """Line 78 – __repr__ body."""

    def test_repr_contains_key_fields(self) -> None:
        from quantlab_validation.validation_request import ValidationRequest

        r = ValidationRequest(
            experiment_id="exp-repr",
            evidence_id="evi-repr",
            validation_type=ValidationType.TIME_SERIES,
            requested_by="user@q.io",
        )
        text = repr(r)
        assert "ValidationRequest" in text
        assert "exp-repr" in text
        assert "TIME_SERIES" in text


class TestRegistrySearchEqualityBranch:
    """Lines 203-204 – non-string equality branch in _matches."""

    def test_search_validator_version_equality(self) -> None:
        registry = ValidationRegistry()
        v = _make_val()
        registry.register(v)
        # validator_version is a str, but searched as exact equality via non-str pattern
        # Use a non-string field; validation_type is StrEnum
        result = registry.search(validation_type=ValidationType.CUSTOM)
        assert len(result) == 1

    def test_search_status_equality_miss(self) -> None:
        registry = ValidationRegistry()
        v = _make_val()
        registry.register(v)
        queued = v.with_status(ValidationStatus.QUEUED)
        registry.update(queued)
        # status != CREATED should not match
        result = registry.search(status=ValidationStatus.CREATED)
        assert len(result) == 0

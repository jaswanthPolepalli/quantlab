"""
Tests for quantlab_validation.exceptions
"""

from __future__ import annotations

import pytest

from quantlab_validation.exceptions import (
    DuplicateRequestException,
    InvalidValidationException,
    InvalidValidationTransitionException,
    ValidationAlreadyExistsException,
    ValidationEngineException,
    ValidationNotFoundException,
    ValidationRegistryException,
    ValidationRequestException,
)


class TestValidationEngineException:
    def test_message_without_id(self) -> None:
        exc = ValidationEngineException("Something went wrong")
        assert str(exc) == "Something went wrong"
        assert exc.validation_id is None

    def test_message_with_id(self) -> None:
        exc = ValidationEngineException("bad", validation_id="val-001")
        assert "[validation_id=val-001]" in str(exc)
        assert exc.validation_id == "val-001"

    def test_is_exception(self) -> None:
        with pytest.raises(ValidationEngineException):
            raise ValidationEngineException("boom")


class TestValidationAlreadyExistsException:
    def test_message(self) -> None:
        exc = ValidationAlreadyExistsException("val-abc")
        assert "val-abc" in str(exc)
        assert exc.validation_id == "val-abc"

    def test_inherits_base(self) -> None:
        exc = ValidationAlreadyExistsException("val-abc")
        assert isinstance(exc, ValidationEngineException)


class TestValidationNotFoundException:
    def test_message(self) -> None:
        exc = ValidationNotFoundException("val-xyz")
        assert "val-xyz" in str(exc)
        assert exc.validation_id == "val-xyz"

    def test_inherits_base(self) -> None:
        exc = ValidationNotFoundException("val-xyz")
        assert isinstance(exc, ValidationEngineException)


class TestInvalidValidationException:
    def test_message_without_id(self) -> None:
        exc = InvalidValidationException("bad definition")
        assert str(exc) == "bad definition"
        assert exc.validation_id is None

    def test_message_with_id(self) -> None:
        exc = InvalidValidationException("bad", validation_id="val-001")
        assert exc.validation_id == "val-001"


class TestInvalidValidationTransitionException:
    def test_fields(self) -> None:
        exc = InvalidValidationTransitionException("CREATED", "RUNNING", "val-001")
        assert exc.from_status == "CREATED"
        assert exc.to_status == "RUNNING"
        assert exc.validation_id == "val-001"

    def test_message_contains_statuses(self) -> None:
        exc = InvalidValidationTransitionException("CREATED", "RUNNING", "val-001")
        msg = str(exc)
        assert "CREATED" in msg
        assert "RUNNING" in msg


class TestValidationRequestException:
    def test_base_message(self) -> None:
        exc = ValidationRequestException("request error")
        assert "request error" in str(exc)
        assert isinstance(exc, ValidationEngineException)

    def test_with_validation_id(self) -> None:
        exc = ValidationRequestException("bad request", validation_id="val-001")
        assert exc.validation_id == "val-001"


class TestDuplicateRequestException:
    def test_fields(self) -> None:
        exc = DuplicateRequestException("req-abc")
        assert exc.request_id == "req-abc"
        assert "req-abc" in str(exc)

    def test_inherits_request_exception(self) -> None:
        exc = DuplicateRequestException("req-001")
        assert isinstance(exc, ValidationRequestException)


class TestValidationRegistryException:
    def test_message(self) -> None:
        exc = ValidationRegistryException("registry error")
        assert "registry error" in str(exc)
        assert isinstance(exc, ValidationEngineException)

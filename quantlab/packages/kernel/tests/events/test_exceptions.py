"""Tests for kernel.events.exceptions."""

from __future__ import annotations

import pytest

from kernel.events.exceptions import (
    DispatchException,
    EventException,
    RegistrationException,
    SubscriberException,
)


class TestEventException:
    def test_base_exception_message(self) -> None:
        exc = EventException("base error")
        assert str(exc) == "base error"
        assert exc.context == {}

    def test_base_exception_with_context(self) -> None:
        exc = EventException("base error", context={"key": "value"})
        assert exc.context == {"key": "value"}

    def test_is_exception(self) -> None:
        exc = EventException("test")
        assert isinstance(exc, Exception)

    def test_repr(self) -> None:
        exc = EventException("msg", context={"a": 1})
        r = repr(exc)
        assert "EventException" in r
        assert "msg" in r

    def test_none_context_defaults_to_empty_dict(self) -> None:
        exc = EventException("test", context=None)
        assert exc.context == {}


class TestSubscriberException:
    def test_basic_creation(self) -> None:
        exc = SubscriberException("subscriber failed")
        assert str(exc) == "subscriber failed"

    def test_with_event_type(self) -> None:
        exc = SubscriberException("failed", event_type="system.startup")
        assert exc.event_type == "system.startup"
        assert exc.context["event_type"] == "system.startup"

    def test_with_subscriber_id(self) -> None:
        exc = SubscriberException("failed", subscriber_id="sub-123")
        assert exc.subscriber_id == "sub-123"
        assert exc.context["subscriber_id"] == "sub-123"

    def test_with_cause(self) -> None:
        cause = ValueError("original")
        exc = SubscriberException("wrapped", cause=cause)
        assert exc.cause is cause
        assert "original" in str(exc.context["cause"])

    def test_inherits_event_exception(self) -> None:
        exc = SubscriberException("test")
        assert isinstance(exc, EventException)

    def test_can_be_raised_and_caught(self) -> None:
        with pytest.raises(SubscriberException, match="subscriber failed"):
            raise SubscriberException("subscriber failed", event_type="x.y")


class TestDispatchException:
    def test_basic_creation(self) -> None:
        exc = DispatchException("dispatch error")
        assert str(exc) == "dispatch error"

    def test_with_event_id_and_type(self) -> None:
        exc = DispatchException("error", event_id="ev-1", event_type="system.crash")
        assert exc.event_id == "ev-1"
        assert exc.event_type == "system.crash"
        assert exc.context["event_id"] == "ev-1"
        assert exc.context["event_type"] == "system.crash"

    def test_inherits_event_exception(self) -> None:
        exc = DispatchException("test")
        assert isinstance(exc, EventException)

    def test_can_be_raised_and_caught(self) -> None:
        with pytest.raises(DispatchException):
            raise DispatchException("fatal dispatch error", event_type="system.x")


class TestRegistrationException:
    def test_basic_creation(self) -> None:
        exc = RegistrationException("invalid registration")
        assert str(exc) == "invalid registration"

    def test_with_event_type(self) -> None:
        exc = RegistrationException("dup", event_type="system.startup")
        assert exc.event_type == "system.startup"
        assert exc.context["event_type"] == "system.startup"

    def test_inherits_event_exception(self) -> None:
        exc = RegistrationException("test")
        assert isinstance(exc, EventException)

    def test_can_be_raised_and_caught(self) -> None:
        with pytest.raises(RegistrationException):
            raise RegistrationException("cannot register", event_type="*")

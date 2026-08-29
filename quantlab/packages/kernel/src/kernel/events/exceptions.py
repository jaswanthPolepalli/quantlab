"""
kernel.events.exceptions
========================
Exception hierarchy for the QuantLab kernel event framework.

All exceptions are concrete, strongly typed, and carry contextual
information to aid diagnostics and upstream error handling.
"""

from __future__ import annotations


class EventException(Exception):
    """Base exception for all kernel event framework errors."""

    def __init__(self, message: str, *, context: dict[str, object] | None = None) -> None:
        super().__init__(message)
        self.context: dict[str, object] = context or {}

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.args[0]!r}, context={self.context!r})"


class SubscriberException(EventException):
    """Raised when a subscriber callback raises during dispatch."""

    def __init__(
        self,
        message: str,
        *,
        event_type: str | None = None,
        subscriber_id: str | None = None,
        cause: BaseException | None = None,
        context: dict[str, object] | None = None,
    ) -> None:
        ctx: dict[str, object] = context or {}
        if event_type is not None:
            ctx["event_type"] = event_type
        if subscriber_id is not None:
            ctx["subscriber_id"] = subscriber_id
        if cause is not None:
            ctx["cause"] = str(cause)
        super().__init__(message, context=ctx)
        self.event_type = event_type
        self.subscriber_id = subscriber_id
        self.cause = cause


class DispatchException(EventException):
    """Raised when the dispatcher encounters an unrecoverable dispatch failure."""

    def __init__(
        self,
        message: str,
        *,
        event_id: str | None = None,
        event_type: str | None = None,
        context: dict[str, object] | None = None,
    ) -> None:
        ctx: dict[str, object] = context or {}
        if event_id is not None:
            ctx["event_id"] = event_id
        if event_type is not None:
            ctx["event_type"] = event_type
        super().__init__(message, context=ctx)
        self.event_id = event_id
        self.event_type = event_type


class RegistrationException(EventException):
    """Raised when subscriber or event-type registration fails validation."""

    def __init__(
        self,
        message: str,
        *,
        event_type: str | None = None,
        context: dict[str, object] | None = None,
    ) -> None:
        ctx: dict[str, object] = context or {}
        if event_type is not None:
            ctx["event_type"] = event_type
        super().__init__(message, context=ctx)
        self.event_type = event_type

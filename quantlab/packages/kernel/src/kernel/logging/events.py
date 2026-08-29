"""
kernel.logging.events
=====================
Structured event types and audit/security/research logging extension points.

This module defines the data contracts for structured events.  It does NOT
implement business logic.  Consumers register :class:`EventSink` instances
to receive typed events and route them to their own destinations (databases,
audit trails, SIEM systems, etc.).

Extension pattern
-----------------
::

    from kernel.logging.events import EventSink, AuditEvent, register_sink

    class MyAuditSink(EventSink):
        def emit(self, event: StructuredEvent) -> None:
            # write to audit database, Splunk, etc.
            ...

    register_sink(MyAuditSink())
"""

from __future__ import annotations

import abc
import contextlib
import threading
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

# ---------------------------------------------------------------------------
# Event category
# ---------------------------------------------------------------------------


class EventCategory(StrEnum):
    """Top-level classification of a structured event."""

    AUDIT = "audit"
    SECURITY = "security"
    RESEARCH = "research"
    SYSTEM = "system"


# ---------------------------------------------------------------------------
# Base event
# ---------------------------------------------------------------------------


@dataclass
class StructuredEvent:
    """Base class for all structured events emitted through the kernel.

    Attributes
    ----------
    category:
        Event category (audit, security, research, system).
    event_type:
        Domain-specific event type identifier (e.g. ``"config.loaded"``).
    message:
        Human-readable description.
    timestamp:
        UTC timestamp of the event.  Auto-populated when omitted.
    correlation_id:
        Optional distributed trace / request correlation identifier.
    actor:
        Identifier of the entity that caused the event (user, service, etc.).
    metadata:
        Arbitrary key-value pairs for domain-specific enrichment.
    """

    category: EventCategory
    event_type: str
    message: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(tz=UTC))
    correlation_id: str | None = None
    actor: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        return {
            "category": self.category.value,
            "event_type": self.event_type,
            "message": self.message,
            "timestamp": self.timestamp.isoformat(),
            "correlation_id": self.correlation_id,
            "actor": self.actor,
            "metadata": self.metadata,
        }


# ---------------------------------------------------------------------------
# Specialised event types
# ---------------------------------------------------------------------------


@dataclass
class AuditEvent(StructuredEvent):
    """An event that must appear in audit trails.

    Attributes
    ----------
    action:
        The action performed (e.g. ``"read"``, ``"write"``, ``"delete"``).
    resource:
        The resource affected (e.g. ``"config"``, ``"strategy:123"``).
    outcome:
        Outcome of the action: ``"success"`` or ``"failure"``.
    """

    action: str = ""
    resource: str = ""
    outcome: str = "success"

    def __post_init__(self) -> None:
        self.category = EventCategory.AUDIT


@dataclass
class SecurityEvent(StructuredEvent):
    """An event related to security (auth failures, privilege escalation, etc.).

    Attributes
    ----------
    severity:
        Severity descriptor: ``"low"``, ``"medium"``, ``"high"``, ``"critical"``.
    source_ip:
        IP address of the originating request, when available.
    """

    severity: str = "medium"
    source_ip: str | None = None

    def __post_init__(self) -> None:
        self.category = EventCategory.SECURITY


@dataclass
class ResearchEvent(StructuredEvent):
    """An event tied to a research experiment lifecycle.

    Attributes
    ----------
    experiment_id:
        Identifier of the experiment this event belongs to.
    dataset_id:
        Identifier of the dataset in use, when applicable.
    """

    experiment_id: str | None = None
    dataset_id: str | None = None

    def __post_init__(self) -> None:
        self.category = EventCategory.RESEARCH


# ---------------------------------------------------------------------------
# Sink protocol
# ---------------------------------------------------------------------------


class EventSink(abc.ABC):
    """Abstract base for event sinks.

    Subclass and implement :meth:`emit` to route events to any destination.
    """

    @abc.abstractmethod
    def emit(self, event: StructuredEvent) -> None:
        """Receive and process a structured event.

        Implementations must not raise; swallow or log errors internally.
        """


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

_registry_lock: threading.Lock = threading.Lock()
_sinks: list[EventSink] = []


def register_sink(sink: EventSink) -> None:
    """Register an :class:`EventSink` to receive all future events.

    Thread-safe.  Sinks are called in registration order.
    """
    with _registry_lock:
        _sinks.append(sink)


def unregister_sink(sink: EventSink) -> None:
    """Remove a previously registered :class:`EventSink`.

    Thread-safe.  Silently ignores sinks that are not registered.
    """
    with _registry_lock, contextlib.suppress(ValueError):
        _sinks.remove(sink)


def emit_event(event: StructuredEvent) -> None:
    """Dispatch *event* to all registered :class:`EventSink` instances.

    Errors raised by individual sinks are swallowed to prevent one bad
    sink from blocking the others.
    """
    with _registry_lock:
        snapshot = list(_sinks)
    for sink in snapshot:
        with contextlib.suppress(Exception):
            sink.emit(event)


def clear_sinks() -> None:
    """Remove all registered sinks.  Intended for use in tests."""
    with _registry_lock:
        _sinks.clear()

"""
kernel.events
=============
QuantLab Kernel Event Framework – public API surface.

Typical usage
-------------
>>> from kernel.events import Event, EventDispatcher
>>> dispatcher = EventDispatcher()
>>> dispatcher.subscribe("system.*", lambda e: print(e.event_type))
>>> dispatcher.publish(Event(event_type="system.startup", source="kernel"))

See ``packages/kernel/src/kernel/events/README.md`` for full documentation.
"""

from __future__ import annotations

from kernel.events.base import Event, EventCategory
from kernel.events.diagnostics import DiagnosticsSnapshot, EventDiagnostics
from kernel.events.dispatcher import EventDispatcher
from kernel.events.exceptions import (
    DispatchException,
    EventException,
    RegistrationException,
    SubscriberException,
)
from kernel.events.filter import (
    EventFilter,
    all_of,
    any_of,
    by_category,
    by_event_type,
    by_metadata_key,
    by_priority,
    by_source,
    negate,
)
from kernel.events.history import EventHistory
from kernel.events.middleware import (
    LoggingMiddleware,
    MetadataMiddleware,
    Middleware,
    NextHandler,
    RejectingMiddleware,
    TimingMiddleware,
    build_pipeline,
)
from kernel.events.priority import EventPriority
from kernel.events.publisher import EventPublisher
from kernel.events.registry import SubscriptionRegistry
from kernel.events.subscriber import SubscriberCallback, Subscription

__all__ = [
    "DiagnosticsSnapshot",
    "DispatchException",
    "Event",
    "EventCategory",
    "EventDiagnostics",
    "EventDispatcher",
    "EventException",
    "EventFilter",
    "EventHistory",
    "EventPriority",
    "EventPublisher",
    "LoggingMiddleware",
    "MetadataMiddleware",
    "Middleware",
    "NextHandler",
    "RegistrationException",
    "RejectingMiddleware",
    "SubscriberCallback",
    "SubscriberException",
    "Subscription",
    "SubscriptionRegistry",
    "TimingMiddleware",
    "all_of",
    "any_of",
    "build_pipeline",
    "by_category",
    "by_event_type",
    "by_metadata_key",
    "by_priority",
    "by_source",
    "negate",
]

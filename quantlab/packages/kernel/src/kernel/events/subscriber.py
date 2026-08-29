"""
kernel.events.subscriber
========================
Subscriber registration model for the QuantLab kernel event framework.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable
from dataclasses import dataclass, field

from kernel.events.base import Event
from kernel.events.filter import EventFilter
from kernel.events.priority import EventPriority

# A subscriber callback: receives an Event, returns nothing.
SubscriberCallback = Callable[[Event], None]


@dataclass(frozen=True, order=False)
class Subscription:
    """Descriptor for a single registered subscriber.

    Attributes
    ----------
    subscription_id:
        Unique identifier for this subscription (UUID v4, auto-generated).
    event_type:
        The event type pattern this subscription matches.  Supports:

        - Exact match: ``"system.startup"``
        - Suffix wildcard: ``"system.*"`` matches any ``system.<anything>``
        - Global wildcard: ``"*"`` matches every event type
    callback:
        The callable invoked when a matching event is dispatched.
    priority:
        Dispatch priority; higher values are called first.
        Defaults to ``EventPriority.NORMAL``.
    filter:
        Optional additional filter; if provided, the callback is only
        invoked when ``filter(event)`` returns ``True``.
    """

    event_type: str
    callback: SubscriberCallback
    priority: int = field(default=int(EventPriority.NORMAL))
    filter: EventFilter | None = field(default=None)
    subscription_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def matches(self, event: Event) -> bool:
        """Return ``True`` if this subscription should handle *event*."""
        if not self._type_matches(event.event_type):
            return False
        return self.filter is None or self.filter(event)

    def _type_matches(self, event_type: str) -> bool:
        """Match *event_type* against the subscription pattern."""
        pattern = self.event_type

        if pattern == "*":
            return True

        if pattern.endswith(".*"):
            prefix = pattern[:-2]
            return event_type == prefix or event_type.startswith(prefix + ".")

        return pattern == event_type

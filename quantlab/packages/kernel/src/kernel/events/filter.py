"""
kernel.events.filter
====================
Event filtering primitives for the QuantLab kernel event framework.

Filters are composable, stateless callables.  They return ``True`` when
an event *passes* (should be dispatched) and ``False`` to *reject* it.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from kernel.events.base import Event
from kernel.events.priority import EventPriority

# A filter is simply: (Event) -> bool
EventFilter = Callable[[Event], bool]


# ---------------------------------------------------------------------------
# Built-in filter factories
# ---------------------------------------------------------------------------


def by_event_type(event_type: str) -> EventFilter:
    """Accept only events whose ``event_type`` exactly matches *event_type*."""

    def _filter(event: Event) -> bool:
        return event.event_type == event_type

    return _filter


def by_source(source: str) -> EventFilter:
    """Accept only events whose ``source`` exactly matches *source*."""

    def _filter(event: Event) -> bool:
        return event.source == source

    return _filter


def by_metadata_key(key: str, value: Any) -> EventFilter:
    """Accept only events that have *key* in metadata equal to *value*."""

    def _filter(event: Event) -> bool:
        return event.metadata.get(key) == value

    return _filter


def by_priority(minimum_priority: int | EventPriority) -> EventFilter:
    """Accept events whose metadata ``priority`` field is >= *minimum_priority*.

    Events without a ``priority`` metadata key are treated as
    ``EventPriority.NORMAL`` (500).
    """
    threshold = int(minimum_priority)

    def _filter(event: Event) -> bool:
        event_priority = int(event.metadata.get("priority", EventPriority.NORMAL))
        return event_priority >= threshold

    return _filter


def by_category(category: str) -> EventFilter:
    """Accept only events whose top-level category matches *category*."""

    def _filter(event: Event) -> bool:
        return event.category == category

    return _filter


# ---------------------------------------------------------------------------
# Combinators
# ---------------------------------------------------------------------------


def all_of(*filters: EventFilter) -> EventFilter:
    """Accept an event only if ALL supplied filters pass (logical AND)."""

    def _filter(event: Event) -> bool:
        return all(f(event) for f in filters)

    return _filter


def any_of(*filters: EventFilter) -> EventFilter:
    """Accept an event if AT LEAST ONE supplied filter passes (logical OR)."""

    def _filter(event: Event) -> bool:
        return any(f(event) for f in filters)

    return _filter


def negate(filt: EventFilter) -> EventFilter:
    """Invert a filter (logical NOT)."""

    def _filter(event: Event) -> bool:
        return not filt(event)

    return _filter

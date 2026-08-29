"""
kernel.events.publisher
=======================
Convenience mixin / base class for event publishers.

Components that need to emit events can either use the dispatcher
directly or subclass :class:`EventPublisher` to get a cleaner API.
"""

from __future__ import annotations

from typing import Any

from kernel.events.base import Event
from kernel.events.dispatcher import EventDispatcher


class EventPublisher:
    """Mixin that provides typed ``publish`` helpers.

    Subclasses supply a dispatcher (via constructor or property) and gain
    convenience methods for publishing events without having to construct
    the full :class:`~kernel.events.base.Event` model themselves.

    Parameters
    ----------
    dispatcher:
        The :class:`~kernel.events.dispatcher.EventDispatcher` to publish
        events through.
    source:
        Default source identifier injected into every published event.
        Defaults to the class name.
    """

    def __init__(
        self,
        dispatcher: EventDispatcher,
        *,
        source: str | None = None,
    ) -> None:
        self._dispatcher = dispatcher
        self._source = source or self.__class__.__name__

    @property
    def dispatcher(self) -> EventDispatcher:
        """The underlying dispatcher."""
        return self._dispatcher

    @property
    def source(self) -> str:
        """The default source identifier for published events."""
        return self._source

    def publish(
        self,
        event_type: str,
        payload: Any = None,
        *,
        metadata: dict[str, Any] | None = None,
        correlation_id: str | None = None,
        causation_id: str | None = None,
        version: str = "1.0.0",
    ) -> Event:
        """Construct and publish an event.

        Parameters
        ----------
        event_type:
            Dot-separated event type string.
        payload:
            Domain-specific data (treated as opaque by the framework).
        metadata:
            Additional metadata key/value pairs.
        correlation_id:
            Optional correlation ID.  If omitted a new UUID is generated.
        causation_id:
            Optional causation ID.
        version:
            Schema version.  Defaults to ``"1.0.0"``.

        Returns
        -------
        Event
            The published event (possibly enriched by middleware).
        """
        kwargs: dict[str, Any] = {
            "event_type": event_type,
            "source": self._source,
            "payload": payload,
            "metadata": metadata or {},
            "version": version,
        }
        if correlation_id is not None:
            kwargs["correlation_id"] = correlation_id
        if causation_id is not None:
            kwargs["causation_id"] = causation_id

        event = Event(**kwargs)
        return self._dispatcher.publish(event)

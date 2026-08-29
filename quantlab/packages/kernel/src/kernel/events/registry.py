"""
kernel.events.registry
======================
Thread-safe subscription registry for the QuantLab kernel event framework.

The registry stores all active :class:`~kernel.events.subscriber.Subscription`
objects and provides efficient lookup by event type.  Wildcard and exact
subscriptions are stored together; lookups iterate all subscriptions and
rely on :meth:`~Subscription.matches` for correctness.

Subscriber registration is O(1) (append).
Lookups are O(S) where S = number of subscriptions, which is acceptable
given typical in-process cardinalities (<1000 subscribers).
"""

from __future__ import annotations

import threading
from collections import defaultdict
from collections.abc import Iterator

from kernel.events.base import Event
from kernel.events.exceptions import RegistrationException
from kernel.events.filter import EventFilter
from kernel.events.priority import EventPriority
from kernel.events.subscriber import SubscriberCallback, Subscription


class SubscriptionRegistry:
    """Thread-safe store for event subscriptions.

    All mutating operations acquire a reentrant lock so the registry is
    safe to use from multiple threads simultaneously.
    """

    def __init__(self) -> None:
        self._lock = threading.RLock()
        # subscription_id → Subscription
        self._by_id: dict[str, Subscription] = {}
        # callback id (id()) → subscription_id set  (dedup guard)
        self._callback_index: dict[int, set[str]] = defaultdict(set)

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    def register(
        self,
        event_type: str,
        callback: SubscriberCallback,
        *,
        priority: int = int(EventPriority.NORMAL),
        filter: EventFilter | None = None,
    ) -> Subscription:
        """Register *callback* for *event_type* and return the Subscription.

        Raises
        ------
        RegistrationException
            If *callback* is already registered for the same *event_type*.
        """
        if not event_type or not event_type.strip():
            raise RegistrationException(
                "event_type must be a non-empty string",
                event_type=event_type,
            )
        if not callable(callback):
            raise RegistrationException(
                "callback must be callable",
                event_type=event_type,
            )

        with self._lock:
            cb_id = id(callback)
            # Check for duplicate (same callback object, same event_type)
            for sub_id in self._callback_index.get(cb_id, set()):
                existing = self._by_id.get(sub_id)
                if existing is not None and existing.event_type == event_type:
                    raise RegistrationException(
                        f"Callback already registered for event_type={event_type!r}. "
                        "Unsubscribe first or use a distinct callback instance.",
                        event_type=event_type,
                    )

            subscription = Subscription(
                event_type=event_type,
                callback=callback,
                priority=priority,
                filter=filter,
            )
            self._by_id[subscription.subscription_id] = subscription
            self._callback_index[cb_id].add(subscription.subscription_id)
            return subscription

    def unregister(self, subscription_id: str) -> bool:
        """Remove the subscription with *subscription_id*.

        Returns
        -------
        bool
            ``True`` if a subscription was removed, ``False`` if not found.
        """
        with self._lock:
            subscription = self._by_id.pop(subscription_id, None)
            if subscription is None:
                return False
            cb_id = id(subscription.callback)
            self._callback_index[cb_id].discard(subscription_id)
            if not self._callback_index[cb_id]:
                del self._callback_index[cb_id]
            return True

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------

    def matching(self, event: Event) -> list[Subscription]:
        """Return all subscriptions that match *event*, sorted by priority desc."""
        with self._lock:
            candidates = [s for s in self._by_id.values() if s.matches(event)]
        # Stable sort: higher priority first, then insertion order (by sub id)
        candidates.sort(key=lambda s: s.priority, reverse=True)
        return candidates

    def all(self) -> list[Subscription]:
        """Return all registered subscriptions (unsorted snapshot)."""
        with self._lock:
            return list(self._by_id.values())

    def get(self, subscription_id: str) -> Subscription | None:
        """Return the subscription with *subscription_id* or ``None``."""
        with self._lock:
            return self._by_id.get(subscription_id)

    def __iter__(self) -> Iterator[Subscription]:
        with self._lock:
            snapshot = list(self._by_id.values())
        return iter(snapshot)

    def __len__(self) -> int:
        with self._lock:
            return len(self._by_id)

    def clear(self) -> None:
        """Remove all subscriptions."""
        with self._lock:
            self._by_id.clear()
            self._callback_index.clear()

    # ------------------------------------------------------------------
    # Type registry helpers
    # ------------------------------------------------------------------

    def registered_event_types(self) -> set[str]:
        """Return the set of all event_type patterns currently subscribed."""
        with self._lock:
            return {s.event_type for s in self._by_id.values()}

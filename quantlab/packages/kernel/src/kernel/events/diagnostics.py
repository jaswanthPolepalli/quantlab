"""
kernel.events.diagnostics
=========================
Runtime diagnostics for the QuantLab kernel event framework.

The :class:`EventDiagnostics` class provides a thread-safe snapshot of
operational metrics exposed by the dispatcher.

All counters are monotonically increasing across the lifetime of the
dispatcher.  Resetting requires creating a new dispatcher instance.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass, field


@dataclass
class DiagnosticsSnapshot:
    """Point-in-time snapshot of dispatcher metrics.

    Attributes
    ----------
    subscriber_count:
        Number of currently registered subscriptions.
    published_count:
        Total number of events published (including rejected ones).
    dispatch_failures:
        Number of events that triggered at least one subscriber error.
    average_dispatch_time_ns:
        Rolling average dispatch time in nanoseconds across all published
        events.  ``0.0`` if no events have been dispatched yet.
    registered_event_types:
        Set of event_type patterns currently subscribed.
    """

    subscriber_count: int = 0
    published_count: int = 0
    dispatch_failures: int = 0
    average_dispatch_time_ns: float = 0.0
    registered_event_types: set[str] = field(default_factory=set)


class EventDiagnostics:
    """Thread-safe accumulator for event dispatcher metrics."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._published_count: int = 0
        self._dispatch_failures: int = 0
        self._total_dispatch_time_ns: int = 0
        self._dispatch_count: int = 0  # events that completed dispatch

    # ------------------------------------------------------------------
    # Mutation helpers (called by EventDispatcher)
    # ------------------------------------------------------------------

    def record_published(self) -> None:
        """Increment the published-events counter."""
        with self._lock:
            self._published_count += 1

    def record_failure(self) -> None:
        """Increment the dispatch-failure counter."""
        with self._lock:
            self._dispatch_failures += 1

    def record_dispatch_time(self, elapsed_ns: int) -> None:
        """Update the rolling average with *elapsed_ns* nanoseconds."""
        with self._lock:
            self._total_dispatch_time_ns += elapsed_ns
            self._dispatch_count += 1

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    def snapshot(
        self,
        *,
        subscriber_count: int,
        registered_event_types: set[str],
    ) -> DiagnosticsSnapshot:
        """Return a point-in-time :class:`DiagnosticsSnapshot`.

        Parameters
        ----------
        subscriber_count:
            Current number of registered subscriptions (supplied by the
            registry at call time).
        registered_event_types:
            Set of event_type patterns currently subscribed.
        """
        with self._lock:
            avg = (
                self._total_dispatch_time_ns / self._dispatch_count
                if self._dispatch_count > 0
                else 0.0
            )
            return DiagnosticsSnapshot(
                subscriber_count=subscriber_count,
                published_count=self._published_count,
                dispatch_failures=self._dispatch_failures,
                average_dispatch_time_ns=avg,
                registered_event_types=set(registered_event_types),
            )

    # ------------------------------------------------------------------
    # Accessors (for direct attribute access)
    # ------------------------------------------------------------------

    @property
    def published_count(self) -> int:
        with self._lock:
            return self._published_count

    @property
    def dispatch_failures(self) -> int:
        with self._lock:
            return self._dispatch_failures

    @property
    def average_dispatch_time_ns(self) -> float:
        with self._lock:
            if self._dispatch_count == 0:
                return 0.0
            return self._total_dispatch_time_ns / self._dispatch_count

"""
kernel.events.history
=====================
Thread-safe in-memory event history for the QuantLab kernel event framework.

The history stores the last *max_size* dispatched events in a fixed-size
circular buffer.  Access patterns:

- ``last()``   – O(1) — most recent event
- ``all()``    – O(N) — full snapshot
- ``filter()`` – O(N) — filtered snapshot
- ``clear()``  – O(1)
"""

from __future__ import annotations

import threading
from collections import deque
from collections.abc import Callable

from kernel.events.base import Event

# A history filter is a simple predicate
HistoryFilter = Callable[[Event], bool]

_DEFAULT_MAX_SIZE: int = 1_000


class EventHistory:
    """Bounded, thread-safe in-memory event history.

    Parameters
    ----------
    max_size:
        Maximum number of events to retain.  When the buffer is full the
        oldest entry is evicted to make room.  Must be >= 1.
    """

    def __init__(self, max_size: int = _DEFAULT_MAX_SIZE) -> None:
        if max_size < 1:
            raise ValueError(f"max_size must be >= 1, got {max_size}")
        self._max_size = max_size
        self._buffer: deque[Event] = deque(maxlen=max_size)
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def append(self, event: Event) -> None:
        """Append *event* to history, evicting the oldest if at capacity."""
        with self._lock:
            self._buffer.append(event)

    def clear(self) -> None:
        """Remove all events from history."""
        with self._lock:
            self._buffer.clear()

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    def last(self) -> Event | None:
        """Return the most recently appended event, or ``None`` if empty."""
        with self._lock:
            if not self._buffer:
                return None
            return self._buffer[-1]

    def all(self) -> list[Event]:
        """Return a chronological snapshot of all stored events."""
        with self._lock:
            return list(self._buffer)

    def filter(self, predicate: HistoryFilter) -> list[Event]:
        """Return events for which *predicate* returns ``True``."""
        with self._lock:
            return [e for e in self._buffer if predicate(e)]

    # ------------------------------------------------------------------
    # Introspection
    # ------------------------------------------------------------------

    @property
    def max_size(self) -> int:
        """Maximum history capacity."""
        return self._max_size

    def __len__(self) -> int:
        with self._lock:
            return len(self._buffer)

    def __repr__(self) -> str:
        return f"EventHistory(max_size={self._max_size}, current_size={len(self)})"

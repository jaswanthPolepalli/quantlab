"""
kernel.events.middleware
========================
Middleware pipeline for the QuantLab kernel event framework.

Middleware intercepts every event before it reaches subscribers.
It may:
  - Inspect the event
  - Modify event *metadata* (NOT payload)
  - Reject the event (return ``None`` to halt the pipeline)
  - Measure timing / log

Middleware is structured as a chain-of-responsibility where each link
calls ``next_handler`` to pass control to the next middleware.
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from collections.abc import Callable

from kernel.events.base import Event

# Type alias for the next-handler callable in the chain
NextHandler = Callable[[Event], Event | None]


# ---------------------------------------------------------------------------
# Abstract base
# ---------------------------------------------------------------------------


class Middleware(ABC):
    """Abstract base class for event middleware.

    Implementors override :meth:`process` and must call
    ``next_handler(event)`` (possibly with a modified event) to continue
    the pipeline, or return ``None`` to reject the event.

    Payload must NOT be modified.
    """

    @abstractmethod
    def process(self, event: Event, next_handler: NextHandler) -> Event | None:
        """Process *event* and optionally forward it.

        Parameters
        ----------
        event:
            The current event (frozen – create a copy via
            ``event.model_copy`` or ``event.with_metadata`` to modify).
        next_handler:
            Callable that forwards the event to the next stage of the
            pipeline.  Returns the (possibly transformed) event or ``None``
            if a downstream middleware rejected it.

        Returns
        -------
        Event | None
            The final event after processing, or ``None`` if the event
            was rejected.
        """


# ---------------------------------------------------------------------------
# Pipeline builder
# ---------------------------------------------------------------------------


def build_pipeline(middleware_list: list[Middleware], terminal: NextHandler) -> NextHandler:
    """Compose *middleware_list* into a single callable chain.

    The *terminal* handler is the last step – typically the actual
    subscriber dispatch logic.

    Middleware is applied left-to-right: ``middleware_list[0]`` runs
    first.
    """
    handler: NextHandler = terminal
    for mw in reversed(middleware_list):
        # Capture the current handler in the closure
        current_handler = handler
        current_mw = mw

        def make_next(cm: Middleware, ch: NextHandler) -> NextHandler:
            def _next(event: Event) -> Event | None:
                return cm.process(event, ch)

            return _next

        handler = make_next(current_mw, current_handler)
    return handler


# ---------------------------------------------------------------------------
# Built-in middleware implementations
# ---------------------------------------------------------------------------


class TimingMiddleware(Middleware):
    """Inject ``_dispatch_duration_ns`` into event metadata.

    Records the nanoseconds taken for the downstream pipeline (including
    subscriber execution) and attaches it to the returned event's metadata.
    """

    def process(self, event: Event, next_handler: NextHandler) -> Event | None:
        start = time.perf_counter_ns()
        result = next_handler(event)
        elapsed_ns = time.perf_counter_ns() - start
        if result is not None:
            result = result.with_metadata(_dispatch_duration_ns=elapsed_ns)
        return result


class MetadataMiddleware(Middleware):
    """Merge a fixed set of metadata key/value pairs into every event."""

    def __init__(self, **static_metadata: object) -> None:
        self._static_metadata = static_metadata

    def process(self, event: Event, next_handler: NextHandler) -> Event | None:
        enriched = event.with_metadata(**self._static_metadata)
        return next_handler(enriched)


class RejectingMiddleware(Middleware):
    """Reject events that match a predicate.

    Events for which ``predicate(event)`` returns ``True`` are dropped
    (``None`` returned); all others are forwarded unchanged.
    """

    def __init__(self, predicate: Callable[[Event], bool]) -> None:
        self._predicate = predicate

    def process(self, event: Event, next_handler: NextHandler) -> Event | None:
        if self._predicate(event):
            return None
        return next_handler(event)


class LoggingMiddleware(Middleware):
    """Emit a structured log entry before and after dispatching an event.

    Accepts any callable as a *log_fn* to remain framework-independent.
    """

    def __init__(
        self,
        log_fn: Callable[[str], None] | None = None,
        *,
        log_before: bool = True,
        log_after: bool = True,
    ) -> None:
        import sys

        self._log_fn = log_fn or (lambda msg: print(msg, file=sys.stderr))
        self._log_before = log_before
        self._log_after = log_after

    def process(self, event: Event, next_handler: NextHandler) -> Event | None:
        if self._log_before:
            self._log_fn(
                f"[event:dispatch:before] type={event.event_type!r} "
                f"id={event.event_id!r} source={event.source!r}"
            )
        result = next_handler(event)
        if self._log_after:
            status = "dispatched" if result is not None else "rejected"
            self._log_fn(
                f"[event:dispatch:after] type={event.event_type!r} "
                f"id={event.event_id!r} status={status!r}"
            )
        return result

"""
kernel.logging.context
======================
Thread-safe, context-variable-based logging context propagation.

Provides a context manager that injects structured metadata (correlation ID,
request ID, session ID, experiment ID, etc.) into every log record emitted
within its scope.  The implementation uses :class:`contextvars.ContextVar`
so it is safe for use in async code, threading, and concurrent.futures.

Public API
----------
::

    from kernel.logging.context import logging_context, current_context

    with logging_context(correlation_id="abc-123", component="my-service"):
        logger.info("handled request")   # record inherits correlation_id
"""

from __future__ import annotations

import uuid
from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar, Token
from dataclasses import dataclass, field, fields
from typing import Any

# ---------------------------------------------------------------------------
# Context data model
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LogContext:
    """Immutable snapshot of the current logging context.

    All fields are optional; absent fields are omitted from log records.
    """

    correlation_id: str | None = None
    request_id: str | None = None
    session_id: str | None = None
    experiment_id: str | None = None
    strategy_id: str | None = None
    dataset_id: str | None = None
    component: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Return a plain dict containing only non-None scalar fields."""
        result: dict[str, Any] = {}
        for f in fields(self):
            if f.name == "extra":
                continue
            val = getattr(self, f.name)
            if val is not None:
                result[f.name] = val
        result.update(self.extra)
        return result

    def merge(self, **kwargs: Any) -> LogContext:
        """Return a new :class:`LogContext` with *kwargs* applied on top.

        Only non-``None`` values from *kwargs* override existing fields.
        Existing scalar values are preserved when the kwarg is ``None``.
        """
        current: dict[str, Any] = {f.name: getattr(self, f.name) for f in fields(self)}
        extra: dict[str, Any] = dict(current.pop("extra") or {})
        scalar_keys: set[str] = {f.name for f in fields(self) if f.name != "extra"}
        new_extra: dict[str, Any] = dict(extra)
        for k, v in kwargs.items():
            if k in scalar_keys:
                # Only override if the incoming value is not None,
                # so that nested contexts inherit parent values.
                if v is not None:
                    current[k] = v
            else:
                new_extra[k] = v
        current["extra"] = new_extra
        return LogContext(**current)


# ---------------------------------------------------------------------------
# Context variable
# ---------------------------------------------------------------------------

_LOG_CONTEXT: ContextVar[LogContext | None] = ContextVar("kernel_log_context", default=None)

_DEFAULT_CONTEXT: LogContext = LogContext()

# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------


def current_context() -> LogContext:
    """Return the active :class:`LogContext` for the current execution context."""
    ctx = _LOG_CONTEXT.get()
    return ctx if ctx is not None else _DEFAULT_CONTEXT


@contextmanager
def logging_context(
    *,
    correlation_id: str | None = None,
    request_id: str | None = None,
    session_id: str | None = None,
    experiment_id: str | None = None,
    strategy_id: str | None = None,
    dataset_id: str | None = None,
    component: str | None = None,
    auto_correlation_id: bool = False,
    **extra: Any,
) -> Generator[LogContext, None, None]:
    """Context manager that pushes structured metadata onto the logging context.

    Parameters
    ----------
    correlation_id:
        Unique identifier for a logical operation or distributed trace.
    request_id:
        Identifier for the current inbound request.
    session_id:
        Identifier for a user or service session.
    experiment_id:
        Research/experiment identifier (future use).
    strategy_id:
        Algorithmic strategy identifier (future use).
    dataset_id:
        Dataset identifier (future use).
    component:
        Override the component name in log records.
    auto_correlation_id:
        When ``True`` and *correlation_id* is ``None``, a new UUID4 is
        generated automatically.
    **extra:
        Arbitrary key-value pairs added to ``LogContext.extra``.

    Yields
    ------
    LogContext
        The newly created context snapshot.
    """
    if auto_correlation_id and correlation_id is None:
        correlation_id = str(uuid.uuid4())

    parent = _LOG_CONTEXT.get() or _DEFAULT_CONTEXT
    merged = parent.merge(
        correlation_id=correlation_id,
        request_id=request_id,
        session_id=session_id,
        experiment_id=experiment_id,
        strategy_id=strategy_id,
        dataset_id=dataset_id,
        component=component,
        **extra,
    )

    token: Token[LogContext | None] = _LOG_CONTEXT.set(merged)
    try:
        yield merged
    finally:
        _LOG_CONTEXT.reset(token)

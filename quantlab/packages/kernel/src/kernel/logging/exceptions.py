"""
kernel.logging.exceptions
=========================
Structured exception logging helpers for the QuantLab Kernel.

Provides utilities that augment standard Python exception logging with
machine-readable context: exception chains, nested causes, and structured
traceback metadata.

The module does NOT define new exception classes – those belong to the
respective domain packages.  It provides *logging helpers* that consume
arbitrary :class:`BaseException` instances and emit structured log records.
"""

from __future__ import annotations

import logging
import sys
import traceback
from types import TracebackType
from typing import Any

# ---------------------------------------------------------------------------
# Type alias
# ---------------------------------------------------------------------------

ExcInfo = tuple[type[BaseException], BaseException, TracebackType | None]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _exc_chain(exc: BaseException) -> list[dict[str, Any]]:
    """Walk the exception chain (__cause__ / __context__) and return a list.

    The list is ordered from outermost (current) to innermost (root cause).
    """
    chain: list[dict[str, Any]] = []
    seen: set[int] = set()
    current: BaseException | None = exc
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        entry: dict[str, Any] = {
            "type": type(current).__name__,
            "module": type(current).__module__,
            "message": str(current),
            "traceback": "".join(
                traceback.format_exception(type(current), current, current.__traceback__)
            ).strip(),
        }
        chain.append(entry)
        # Prefer explicit cause over implicit context.
        if current.__cause__ is not None:
            current = current.__cause__
        elif current.__context__ is not None and not current.__suppress_context__:
            current = current.__context__
        else:
            break
    return chain


def log_exception(
    logger: logging.Logger,
    exc: BaseException,
    message: str = "An exception occurred",
    level: int = logging.ERROR,
    *,
    include_chain: bool = True,
    **metadata: Any,
) -> None:
    """Emit a structured exception log record.

    Captures the full exception chain and attaches it as ``metadata.exception``
    so that log aggregators can index individual exception types without
    parsing free-form traceback strings.

    Parameters
    ----------
    logger:
        Logger instance to emit the record.
    exc:
        The exception to log.
    message:
        Primary log message.
    level:
        Level at which the record is emitted.  Defaults to ``ERROR``.
    include_chain:
        When ``True`` (default), the full ``__cause__`` / ``__context__``
        chain is captured.  Set to ``False`` to record only the outermost
        exception.
    **metadata:
        Arbitrary key-value pairs added to ``record.metadata``.
    """
    chain = _exc_chain(exc) if include_chain else [_exc_chain(exc)[0]]

    exc_info: ExcInfo = (type(exc), exc, exc.__traceback__)

    record = logger.makeRecord(
        name=logger.name,
        level=level,
        fn="",
        lno=0,
        msg=message,
        args=(),
        exc_info=exc_info,  # type: ignore[arg-type]
    )

    record.metadata = {  # type: ignore[attr-defined]
        "exception_chain": chain,
        **metadata,
    }

    logger.handle(record)


def log_current_exception(
    logger: logging.Logger,
    message: str = "An exception occurred",
    level: int = logging.ERROR,
    *,
    include_chain: bool = True,
    **metadata: Any,
) -> None:
    """Log the currently active exception (from an ``except`` block).

    Equivalent to calling :func:`log_exception` with ``sys.exc_info()`` but
    raises :class:`RuntimeError` when called outside an exception handler.

    Parameters
    ----------
    logger:
        Logger instance to emit the record.
    message:
        Primary log message.
    level:
        Level at which the record is emitted.  Defaults to ``ERROR``.
    include_chain:
        When ``True`` (default), the full exception chain is captured.
    **metadata:
        Arbitrary key-value pairs added to ``record.metadata``.
    """
    _exc_type, exc_value, _ = sys.exc_info()
    if exc_value is None:
        raise RuntimeError("log_current_exception() must be called from within an except block.")
    log_exception(
        logger,
        exc_value,
        message=message,
        level=level,
        include_chain=include_chain,
        **metadata,
    )

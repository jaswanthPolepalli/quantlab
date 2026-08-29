"""
kernel.logging.handlers
=======================
Pre-built handler factory helpers for common logging destinations.

Handlers provided:

* :func:`console_handler` – coloured / plain console output.
* :func:`file_handler`    – plain file handler with configurable mode.
* :func:`rotating_handler` – size-based rotating file handler.
* :func:`memory_handler`   – in-memory buffer, useful for testing.
* :func:`null_handler`     – no-op handler (library default).

All handlers accept an optional *formatter* parameter.  When omitted a
default formatter appropriate to the handler type is applied.

Design note
-----------
The public API is pure factory functions returning standard
:class:`logging.Handler` instances.  Future backends (OpenTelemetry,
Loki, Elastic) can be added without changing this module's interface –
callers configure handlers independently of the logger factory.
"""

from __future__ import annotations

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Literal

from kernel.logging.formatter import ConsoleFormatter, JSONFormatter

# ---------------------------------------------------------------------------
# Public factories
# ---------------------------------------------------------------------------


def console_handler(
    *,
    level: int = logging.DEBUG,
    formatter: logging.Formatter | None = None,
    stream: Literal["stdout", "stderr"] = "stderr",
    use_colour: bool | None = None,
) -> logging.StreamHandler:  # type: ignore[type-arg]
    """Build a :class:`logging.StreamHandler` for console output.

    Parameters
    ----------
    level:
        Minimum level this handler will emit.
    formatter:
        Custom formatter.  Defaults to :class:`~kernel.logging.formatter.ConsoleFormatter`.
    stream:
        Output stream – ``"stdout"`` or ``"stderr"`` (default).
    use_colour:
        Force colour on/off.  ``None`` means auto-detect from the stream's
        ``isatty()`` attribute.
    """
    target = sys.stdout if stream == "stdout" else sys.stderr
    handler = logging.StreamHandler(stream=target)
    handler.setLevel(level)
    if formatter is None:
        _use_colour = (
            use_colour
            if use_colour is not None
            else (hasattr(target, "isatty") and target.isatty())
        )
        formatter = ConsoleFormatter(use_colour=_use_colour)
    handler.setFormatter(formatter)
    return handler


def json_console_handler(
    *,
    level: int = logging.DEBUG,
    stream: Literal["stdout", "stderr"] = "stderr",
) -> logging.StreamHandler:  # type: ignore[type-arg]
    """Build a console handler that emits JSON (suitable for log pipelines)."""
    target = sys.stdout if stream == "stdout" else sys.stderr
    handler = logging.StreamHandler(stream=target)
    handler.setLevel(level)
    handler.setFormatter(JSONFormatter())
    return handler


def file_handler(
    path: str | Path,
    *,
    level: int = logging.DEBUG,
    mode: str = "a",
    encoding: str = "utf-8",
    formatter: logging.Formatter | None = None,
) -> logging.FileHandler:
    """Build a :class:`logging.FileHandler` for structured file output.

    Parameters
    ----------
    path:
        Destination file path.  Parent directories must exist.
    level:
        Minimum level this handler will emit.
    mode:
        File open mode (``"a"`` append, ``"w"`` truncate).
    encoding:
        File encoding, default ``"utf-8"``.
    formatter:
        Custom formatter.  Defaults to :class:`~kernel.logging.formatter.JSONFormatter`.
    """
    handler = logging.FileHandler(filename=str(path), mode=mode, encoding=encoding)
    handler.setLevel(level)
    handler.setFormatter(formatter or JSONFormatter())
    return handler


def rotating_handler(
    path: str | Path,
    *,
    level: int = logging.DEBUG,
    max_bytes: int = 10 * 1024 * 1024,
    backup_count: int = 5,
    encoding: str = "utf-8",
    formatter: logging.Formatter | None = None,
) -> logging.handlers.RotatingFileHandler:
    """Build a :class:`logging.handlers.RotatingFileHandler`.

    Parameters
    ----------
    path:
        Destination file path.
    level:
        Minimum level this handler will emit.
    max_bytes:
        Maximum file size in bytes before rotation.  Defaults to 10 MiB.
    backup_count:
        Number of rotated backup files to retain.
    encoding:
        File encoding, default ``"utf-8"``.
    formatter:
        Custom formatter.  Defaults to :class:`~kernel.logging.formatter.JSONFormatter`.
    """
    handler = logging.handlers.RotatingFileHandler(
        filename=str(path),
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding=encoding,
    )
    handler.setLevel(level)
    handler.setFormatter(formatter or JSONFormatter())
    return handler


def memory_handler(
    *,
    capacity: int = 1000,
    level: int = logging.DEBUG,
    target: logging.Handler | None = None,
    flush_level: int = logging.ERROR,
) -> logging.handlers.MemoryHandler:
    """Build a :class:`logging.handlers.MemoryHandler`.

    Buffers records in memory and flushes to *target* when *capacity* is
    reached or a record at *flushLevel* or above arrives.  Useful for
    testing and deferred-write scenarios.

    Parameters
    ----------
    capacity:
        Number of records to buffer before auto-flushing.
    level:
        Minimum level this handler will emit.
    target:
        Downstream handler to flush to.  When ``None`` records are discarded
        on flush.
    flush_level:
        Level at which an immediate flush is triggered.
    """
    handler = logging.handlers.MemoryHandler(
        capacity=capacity,
        flushLevel=flush_level,
        target=target,
    )
    handler.setLevel(level)
    return handler


def null_handler() -> logging.NullHandler:
    """Return a :class:`logging.NullHandler` (the library default)."""
    return logging.NullHandler()

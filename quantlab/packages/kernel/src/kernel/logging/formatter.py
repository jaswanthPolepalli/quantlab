"""
kernel.logging.formatter
========================
Log formatters for the QuantLab Kernel logging subsystem.

Three formatters are provided:

* :class:`JSONFormatter` – machine-readable, newline-delimited JSON.
* :class:`ConsoleFormatter` – human-readable coloured text for TTY output.
* :class:`PrettyFormatter` – indented JSON for local debugging sessions.

All formatters inject the current :class:`~kernel.logging.context.LogContext`
fields into every record they format.
"""

from __future__ import annotations

import json
import logging
import os
import traceback
from datetime import UTC, datetime
from typing import Any

from kernel.logging.context import current_context
from kernel.logging.levels import TRACE, level_name

# ---------------------------------------------------------------------------
# ANSI colour palette (only used by ConsoleFormatter)
# ---------------------------------------------------------------------------

_RESET = "\033[0m"
_BOLD = "\033[1m"
_DIM = "\033[2m"

_LEVEL_COLOURS: dict[int, str] = {
    TRACE: "\033[36m",  # cyan
    logging.DEBUG: "\033[34m",  # blue
    logging.INFO: "\033[32m",  # green
    logging.WARNING: "\033[33m",  # yellow
    logging.ERROR: "\033[31m",  # red
    logging.CRITICAL: "\033[35m",  # magenta
}


def _colour(text: str, code: str, *, use_colour: bool) -> str:
    if not use_colour:
        return text
    return f"{code}{text}{_RESET}"


# ---------------------------------------------------------------------------
# Shared record enrichment
# ---------------------------------------------------------------------------

_APPLICATION_VERSION: str = os.environ.get("APPLICATION_VERSION", "0.0.0")
_ENVIRONMENT: str = os.environ.get("ENVIRONMENT", "development")


def _build_record_dict(record: logging.LogRecord) -> dict[str, Any]:
    """Build the canonical structured dict for a log record.

    Enriches the record with the current :class:`LogContext` and standard
    system fields (thread, process, timestamp, etc.).
    """
    ctx = current_context()
    ctx_dict = ctx.to_dict()

    # Determine component: context overrides logger name hierarchy.
    component = ctx_dict.pop("component", None) or record.name

    timestamp = datetime.fromtimestamp(record.created, tz=UTC).isoformat()

    data: dict[str, Any] = {
        "timestamp": timestamp,
        "level": level_name(record.levelno),
        "component": component,
        "message": record.getMessage(),
        "thread": record.thread,
        "thread_name": record.threadName,
        "process": record.process,
        "environment": _ENVIRONMENT,
        "application_version": _APPLICATION_VERSION,
    }

    # Inject context scalars.
    for key in (
        "correlation_id",
        "request_id",
        "session_id",
        "experiment_id",
        "strategy_id",
        "dataset_id",
    ):
        val = ctx_dict.get(key)
        if val is not None:
            data[key] = val

    # Extra context fields go into metadata.
    extra_ctx = {k: v for k, v in ctx_dict.items() if k not in data}

    # duration_ms injected by timing helpers.
    if hasattr(record, "duration_ms"):
        data["duration_ms"] = record.duration_ms  # type: ignore[attr-defined]

    # Caller-supplied extra metadata.
    metadata: dict[str, Any] = {}
    if hasattr(record, "metadata") and isinstance(record.metadata, dict):  # type: ignore[attr-defined]
        metadata.update(record.metadata)  # type: ignore[attr-defined]
    metadata.update(extra_ctx)
    if metadata:
        data["metadata"] = metadata

    # Exception info.
    if record.exc_info:
        data["exception"] = _format_exception(record)

    # Stack info (e.g. from logger.exception with stack_info=True).
    if record.stack_info:
        data["stack_info"] = record.stack_info

    return data


def _format_exception(record: logging.LogRecord) -> dict[str, Any]:
    """Return a structured representation of exception info."""
    exc_type, exc_value, exc_tb = record.exc_info  # type: ignore[misc]
    if exc_type is None or exc_value is None:
        return {}
    tb_lines = traceback.format_exception(exc_type, exc_value, exc_tb)
    return {
        "type": exc_type.__name__,
        "module": exc_type.__module__,
        "message": str(exc_value),
        "traceback": "".join(tb_lines).strip(),
    }


# ---------------------------------------------------------------------------
# Formatters
# ---------------------------------------------------------------------------


class JSONFormatter(logging.Formatter):
    """Format log records as newline-delimited JSON.

    Suitable for log aggregation pipelines (Loki, Elastic, Cloud Logging).
    """

    def __init__(self, *, sort_keys: bool = False, ensure_ascii: bool = False) -> None:
        super().__init__()
        self._sort_keys = sort_keys
        self._ensure_ascii = ensure_ascii

    def format(self, record: logging.LogRecord) -> str:
        data = _build_record_dict(record)
        return json.dumps(
            data, sort_keys=self._sort_keys, ensure_ascii=self._ensure_ascii, default=str
        )


class PrettyFormatter(logging.Formatter):
    """Format log records as indented JSON for human debugging sessions."""

    def __init__(self, *, indent: int = 2, sort_keys: bool = True) -> None:
        super().__init__()
        self._indent = indent
        self._sort_keys = sort_keys

    def format(self, record: logging.LogRecord) -> str:
        data = _build_record_dict(record)
        return json.dumps(data, indent=self._indent, sort_keys=self._sort_keys, default=str)


class ConsoleFormatter(logging.Formatter):
    """Format log records as human-readable coloured text.

    Automatically disables colour when the output stream is not a TTY or
    when the ``NO_COLOR`` environment variable is set.
    """

    _NO_COLOR: bool = "NO_COLOR" in os.environ

    def __init__(self, *, use_colour: bool | None = None, datefmt: str | None = None) -> None:
        super().__init__(datefmt=datefmt)
        if use_colour is None:
            self._use_colour = not self._NO_COLOR
        else:
            self._use_colour = use_colour

    def format(self, record: logging.LogRecord) -> str:
        ctx = current_context()
        ctx_dict = ctx.to_dict()
        component = ctx_dict.get("component") or record.name

        timestamp = (
            datetime.fromtimestamp(record.created, tz=UTC).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]
            + "Z"
        )

        colour = _LEVEL_COLOURS.get(record.levelno, "")
        lvl = _colour(f"{level_name(record.levelno):<8}", colour, use_colour=self._use_colour)
        ts = _colour(timestamp, _DIM, use_colour=self._use_colour)
        comp = _colour(f"[{component}]", _BOLD, use_colour=self._use_colour)
        msg = record.getMessage()

        parts = [ts, lvl, comp, msg]

        # Append correlation id when present.
        cid = ctx_dict.get("correlation_id")
        if cid:
            parts.append(_colour(f"cid={cid}", _DIM, use_colour=self._use_colour))

        # Append duration when present.
        if hasattr(record, "duration_ms"):
            parts.append(
                _colour(f"duration={record.duration_ms:.3f}ms", _DIM, use_colour=self._use_colour)  # type: ignore[attr-defined]
            )

        line = "  ".join(parts)

        # Append exception info.
        if record.exc_info:
            exc_text = self.formatException(record.exc_info)
            line = f"{line}\n{exc_text}"

        if record.stack_info:
            line = f"{line}\n{self.formatStack(record.stack_info)}"

        return line

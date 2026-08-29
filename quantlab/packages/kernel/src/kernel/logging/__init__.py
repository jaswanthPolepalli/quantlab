"""
kernel.logging
==============
Public API for the QuantLab Kernel logging subsystem.

This module is the single import surface for all logging primitives used
across the QuantLab platform.  It re-exports the three primary symbols
specified in the milestone:

* :func:`get_logger` – logger factory.
* :func:`logging_context` – thread/async-safe context propagation.
* :func:`timed` – performance timing decorator.

Quick start
-----------
::

    from kernel.logging import get_logger, logging_context, timed

    logger = get_logger("myapp.service")

    with logging_context(correlation_id="abc-123"):
        logger.info("Processing request")

    @timed
    def heavy_computation():
        ...

Architecture
------------
The subsystem is composed of focused, single-responsibility modules:

* ``levels``     – custom TRACE level and level-name resolution.
* ``context``    – :class:`LogContext` and :func:`logging_context`.
* ``formatter``  – :class:`JSONFormatter`, :class:`ConsoleFormatter`, :class:`PrettyFormatter`.
* ``handlers``   – handler factories (console, file, rotating, memory, null).
* ``logger``     – :class:`KernelLogger` extension.
* ``factory``    – :func:`get_logger` and :func:`configure`.
* ``timing``     – :class:`Stopwatch`, :func:`timed_block`, :func:`timed`.
* ``exceptions`` – :func:`log_exception`, :func:`log_current_exception`.
* ``events``     – structured audit/security/research event types and sinks.
"""

from __future__ import annotations

from kernel.logging.context import LogContext, current_context, logging_context
from kernel.logging.events import (
    AuditEvent,
    EventCategory,
    EventSink,
    ResearchEvent,
    SecurityEvent,
    StructuredEvent,
    clear_sinks,
    emit_event,
    register_sink,
    unregister_sink,
)
from kernel.logging.exceptions import log_current_exception, log_exception
from kernel.logging.factory import add_handler, configure, get_logger
from kernel.logging.formatter import ConsoleFormatter, JSONFormatter, PrettyFormatter
from kernel.logging.handlers import (
    console_handler,
    file_handler,
    json_console_handler,
    memory_handler,
    null_handler,
    rotating_handler,
)
from kernel.logging.levels import (
    CRITICAL,
    DEBUG,
    ERROR,
    INFO,
    TRACE,
    WARNING,
    level_name,
    resolve_level,
)
from kernel.logging.logger import KernelLogger
from kernel.logging.timing import Stopwatch, timed, timed_block

__all__ = [
    "CRITICAL",
    "DEBUG",
    "ERROR",
    "INFO",
    # Levels
    "TRACE",
    "WARNING",
    "AuditEvent",
    "ConsoleFormatter",
    "EventCategory",
    "EventSink",
    # Formatters
    "JSONFormatter",
    # Logger class
    "KernelLogger",
    "LogContext",
    "PrettyFormatter",
    "ResearchEvent",
    "SecurityEvent",
    "Stopwatch",
    # Events
    "StructuredEvent",
    "add_handler",
    "clear_sinks",
    "configure",
    # Handlers
    "console_handler",
    "current_context",
    "emit_event",
    "file_handler",
    # Factory
    "get_logger",
    "json_console_handler",
    "level_name",
    "log_current_exception",
    # Exception helpers
    "log_exception",
    # Context
    "logging_context",
    "memory_handler",
    "null_handler",
    "register_sink",
    "resolve_level",
    "rotating_handler",
    # Timing
    "timed",
    "timed_block",
    "unregister_sink",
]

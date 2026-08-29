"""
kernel.logging.factory
======================
Logger factory for the QuantLab Kernel logging subsystem.

Provides :func:`get_logger` – the single entry point for obtaining a
:class:`~kernel.logging.logger.KernelLogger` instance within any QuantLab
component.  The factory registers :class:`~kernel.logging.logger.KernelLogger`
as the default logger class for the ``kernel`` hierarchy and caches logger
instances (Python's logging module already does this, but this factory adds
configuration conveniences on top).

Usage
-----
::

    from kernel.logging import get_logger

    logger = get_logger("kernel.config")
    logger.info("Configuration loaded successfully")
    logger.trace("Raw config dict: %s", raw)

Configuration
-------------
Call :func:`configure` once at application startup to set the root level
and attach handlers.  :func:`get_logger` works without calling
:func:`configure` first (it falls back to a ``NullHandler``-only logger
so that libraries remain silent by default).
"""

from __future__ import annotations

import logging
import threading

from kernel.logging.handlers import console_handler, null_handler
from kernel.logging.levels import TRACE, resolve_level
from kernel.logging.logger import KernelLogger

# ---------------------------------------------------------------------------
# Register KernelLogger as the class for the kernel namespace
# ---------------------------------------------------------------------------

logging.setLoggerClass(KernelLogger)

_FACTORY_LOCK = threading.Lock()
_CONFIGURED: bool = False

# ---------------------------------------------------------------------------
# Internal root logger for the kernel namespace
# ---------------------------------------------------------------------------

_KERNEL_ROOT_LOGGER_NAME = "kernel"


def _get_kernel_root() -> KernelLogger:
    """Return the root logger for the ``kernel`` namespace.

    Since :func:`logging.setLoggerClass` was called at module import time
    with :class:`KernelLogger`, newly created loggers in the ``kernel``
    hierarchy are already ``KernelLogger`` instances.  The guard below
    handles the edge case where a plain :class:`logging.Logger` was
    instantiated before the class was registered (e.g. in some test setups).
    """
    logger = logging.getLogger(_KERNEL_ROOT_LOGGER_NAME)
    if isinstance(logger, KernelLogger):
        return logger
    # Plain Logger encountered – upgrade to KernelLogger.
    kernel_logger = KernelLogger(_KERNEL_ROOT_LOGGER_NAME)
    kernel_logger.handlers = list(logger.handlers)
    kernel_logger.setLevel(logger.level)
    kernel_logger.propagate = logger.propagate
    logging.Logger.manager.loggerDict[_KERNEL_ROOT_LOGGER_NAME] = kernel_logger
    return kernel_logger


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def get_logger(component_name: str) -> KernelLogger:
    """Obtain a :class:`~kernel.logging.logger.KernelLogger` for *component_name*.

    Parameters
    ----------
    component_name:
        Dot-separated component identifier following Python logger hierarchy
        conventions (e.g. ``"kernel.config"``, ``"myapp.services.pricing"``).

    Returns
    -------
    KernelLogger
        A configured :class:`KernelLogger` instance.  If the same name is
        requested multiple times the same instance is returned (Python's
        logger manager guarantees this).

    Notes
    -----
    When :func:`configure` has not been called the returned logger has a
    single :class:`~logging.NullHandler` attached to its root parent,
    meaning no output is produced.  This conforms to Python best-practice
    for library code.
    """
    # Ensure the kernel root logger has at least a NullHandler.
    _ensure_null_handler()

    logger = logging.getLogger(component_name)

    # All loggers created after setLoggerClass(KernelLogger) are already
    # KernelLogger instances.  The isinstance guard below is a safety net for
    # loggers created before module import or in unusual test scenarios.
    if not isinstance(logger, KernelLogger):
        kernel_logger = KernelLogger(component_name)
        kernel_logger.parent = logger.parent
        kernel_logger.handlers = list(logger.handlers)
        kernel_logger.setLevel(logger.level)
        kernel_logger.propagate = logger.propagate
        logging.Logger.manager.loggerDict[component_name] = kernel_logger
        return kernel_logger

    return logger


def configure(
    *,
    level: int | str = logging.INFO,
    handlers: list[logging.Handler] | None = None,
    propagate: bool = False,
    capture_warnings: bool = True,
) -> KernelLogger:
    """Configure the kernel root logger.

    Should be called once at application startup.  Subsequent calls update
    the existing configuration (idempotent for the same arguments).

    Parameters
    ----------
    level:
        Minimum level for the kernel root logger.  Accepts a numeric level
        or a string name (including ``"TRACE"``).
    handlers:
        List of :class:`logging.Handler` instances to attach.  When omitted
        a default :func:`~kernel.logging.handlers.console_handler` is added.
    propagate:
        Whether to propagate records to the root Python logger.
    capture_warnings:
        When ``True``, redirects :mod:`warnings` through the logging system.

    Returns
    -------
    KernelLogger
        The configured kernel root logger.
    """
    global _CONFIGURED

    with _FACTORY_LOCK:
        numeric_level = resolve_level(level) if isinstance(level, str) else level
        root = _get_kernel_root()
        root.setLevel(numeric_level)
        root.propagate = propagate

        if handlers is None:
            handlers = [console_handler(level=numeric_level)]

        # Remove existing handlers to avoid duplication on re-configuration.
        root.handlers.clear()
        for h in handlers:
            root.addHandler(h)

        if capture_warnings:
            logging.captureWarnings(True)

        _CONFIGURED = True

    return root


def add_handler(handler: logging.Handler, logger_name: str = _KERNEL_ROOT_LOGGER_NAME) -> None:
    """Attach *handler* to the named logger.

    Convenience wrapper for adding handlers post-configuration without
    having to call :func:`configure` again.

    Parameters
    ----------
    handler:
        :class:`logging.Handler` instance to attach.
    logger_name:
        Logger name (defaults to the kernel root).
    """
    logging.getLogger(logger_name).addHandler(handler)


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

_NULL_HANDLER_INSTALLED: bool = False


def _ensure_null_handler() -> None:
    """Attach a NullHandler to the kernel root if no handlers are present.

    This function is intentionally idempotent and thread-safe.  It uses a
    module-level boolean flag plus a double-checked lock to avoid repeated
    work after the first call.
    """
    global _NULL_HANDLER_INSTALLED
    if _NULL_HANDLER_INSTALLED:
        return
    with _FACTORY_LOCK:
        if _NULL_HANDLER_INSTALLED:
            return
        root = logging.getLogger(_KERNEL_ROOT_LOGGER_NAME)
        if not root.handlers:
            root.addHandler(null_handler())
        # Open the root logger to all levels; individual handlers filter.
        root.setLevel(TRACE)
        _NULL_HANDLER_INSTALLED = True

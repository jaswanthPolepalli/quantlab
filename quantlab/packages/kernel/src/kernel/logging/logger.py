"""
kernel.logging.logger
=====================
:class:`KernelLogger` – the primary logger class for the QuantLab Kernel.

Extends :class:`logging.Logger` with:

* ``trace()`` – custom TRACE level method.
* ``audit()`` – structured audit log emission via the events subsystem.
* ``exception_structured()`` – structured exception logging with chain support.
* Automatic context enrichment on every ``makeRecord`` call.

Consumers should obtain instances via :func:`~kernel.logging.factory.get_logger`
rather than instantiating :class:`KernelLogger` directly.
"""

from __future__ import annotations

import logging
from typing import Any

from kernel.logging.context import current_context
from kernel.logging.events import AuditEvent, emit_event
from kernel.logging.exceptions import log_exception
from kernel.logging.levels import TRACE


class KernelLogger(logging.Logger):
    """Extended logger with TRACE level, structured exception logging, and context injection."""

    # ------------------------------------------------------------------
    # TRACE level support
    # ------------------------------------------------------------------

    def trace(self, msg: object, *args: Any, **kwargs: Any) -> None:
        """Emit a log record at the TRACE (5) level."""
        if self.isEnabledFor(TRACE):
            self._log(TRACE, msg, args, **kwargs)

    # ------------------------------------------------------------------
    # Structured exception logging
    # ------------------------------------------------------------------

    def exception_structured(
        self,
        exc: BaseException,
        message: str = "An exception occurred",
        level: int = logging.ERROR,
        *,
        include_chain: bool = True,
        **metadata: Any,
    ) -> None:
        """Emit a structured exception log record with chain support.

        Parameters
        ----------
        exc:
            The exception instance to log.
        message:
            Human-readable description.
        level:
            Log level for the record.  Defaults to ``ERROR``.
        include_chain:
            When ``True``, the full ``__cause__`` / ``__context__`` chain
            is captured in ``metadata.exception_chain``.
        **metadata:
            Arbitrary key-value pairs appended to the record metadata.
        """
        log_exception(
            self,
            exc,
            message=message,
            level=level,
            include_chain=include_chain,
            **metadata,
        )

    # ------------------------------------------------------------------
    # Audit logging
    # ------------------------------------------------------------------

    def audit(
        self,
        event_type: str,
        message: str,
        *,
        action: str = "",
        resource: str = "",
        outcome: str = "success",
        actor: str | None = None,
        **metadata: Any,
    ) -> None:
        """Emit an audit event and a corresponding log record.

        The event is dispatched to all registered :class:`~kernel.logging.events.EventSink`
        instances and also emitted as an ``INFO`` log record so that it
        appears in standard log streams.

        Parameters
        ----------
        event_type:
            Domain-specific event type identifier (e.g. ``"config.loaded"``).
        message:
            Human-readable description of the audit event.
        action:
            The action performed (``"read"``, ``"write"``, ``"delete"``).
        resource:
            The resource affected.
        outcome:
            ``"success"`` or ``"failure"``.
        actor:
            Identity of the entity that caused the event.
        **metadata:
            Arbitrary key-value pairs stored in the event metadata.
        """
        ctx = current_context()
        event = AuditEvent(
            category=__import__(
                "kernel.logging.events", fromlist=["EventCategory"]
            ).EventCategory.AUDIT,
            event_type=event_type,
            message=message,
            correlation_id=ctx.correlation_id,
            actor=actor,
            action=action,
            resource=resource,
            outcome=outcome,
            metadata=metadata,
        )
        emit_event(event)
        self.info(
            message,
            extra={
                "metadata": {
                    "audit_event_type": event_type,
                    "action": action,
                    "resource": resource,
                    "outcome": outcome,
                    "actor": actor,
                    **metadata,
                }
            },
        )

    # ------------------------------------------------------------------
    # makeRecord override – injects context metadata
    # ------------------------------------------------------------------

    def makeRecord(  # noqa: N802
        self,
        name: str,
        level: int,
        fn: str,
        lno: int,
        msg: object,
        args: Any,
        exc_info: Any,
        func: str | None = None,
        extra: dict[str, Any] | None = None,
        sinfo: str | None = None,
    ) -> logging.LogRecord:
        """Create a :class:`logging.LogRecord` enriched with current context.

        Merges any ``extra["metadata"]`` dict supplied by the caller with the
        current :class:`~kernel.logging.context.LogContext` extra fields.
        """
        record = super().makeRecord(name, level, fn, lno, msg, args, exc_info, func, extra, sinfo)
        ctx = current_context()

        # Propagate scalar context IDs onto the record so formatters can
        # access them without importing the context module directly.
        if ctx.correlation_id and not hasattr(record, "correlation_id"):
            record.correlation_id = ctx.correlation_id  # type: ignore[attr-defined]
        if ctx.request_id and not hasattr(record, "request_id"):
            record.request_id = ctx.request_id  # type: ignore[attr-defined]
        if ctx.session_id and not hasattr(record, "session_id"):
            record.session_id = ctx.session_id  # type: ignore[attr-defined]

        return record

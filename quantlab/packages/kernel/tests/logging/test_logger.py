"""Tests for kernel.logging.logger (KernelLogger)."""

from __future__ import annotations

import logging
import logging.handlers

from kernel.logging.context import logging_context
from kernel.logging.events import EventCategory, StructuredEvent, clear_sinks, register_sink
from kernel.logging.levels import TRACE


def _buf_logger(name: str) -> tuple[logging.Logger, logging.handlers.MemoryHandler]:
    buf = logging.handlers.MemoryHandler(capacity=100, flushLevel=logging.CRITICAL)
    logger = logging.getLogger(name)
    logger.handlers.clear()
    logger.addHandler(buf)
    logger.setLevel(TRACE)
    return logger, buf


class TestKernelLoggerTrace:
    def test_trace_level_emitted(self) -> None:
        logger, buf = _buf_logger("kernel.kl.trace")
        logger.trace("trace msg")  # type: ignore[attr-defined]
        assert any("trace msg" in r.getMessage() for r in buf.buffer)

    def test_trace_not_emitted_above_level(self) -> None:
        logger, buf = _buf_logger("kernel.kl.trace.suppress")
        logger.setLevel(logging.DEBUG)
        logger.trace("hidden")  # type: ignore[attr-defined]
        assert not any("hidden" in r.getMessage() for r in buf.buffer)


class TestKernelLoggerContextInjection:
    def test_correlation_id_on_record(self) -> None:
        logger, buf = _buf_logger("kernel.kl.ctx.cid")
        with logging_context(correlation_id="cid-test"):
            logger.info("msg")
        record = buf.buffer[-1]
        assert hasattr(record, "correlation_id")
        assert record.correlation_id == "cid-test"  # type: ignore[attr-defined]

    def test_request_id_on_record(self) -> None:
        logger, buf = _buf_logger("kernel.kl.ctx.rid")
        with logging_context(request_id="req-test"):
            logger.info("msg")
        record = buf.buffer[-1]
        assert hasattr(record, "request_id")
        assert record.request_id == "req-test"  # type: ignore[attr-defined]

    def test_session_id_on_record(self) -> None:
        logger, buf = _buf_logger("kernel.kl.ctx.sid")
        with logging_context(session_id="sess-test"):
            logger.info("msg")
        record = buf.buffer[-1]
        assert hasattr(record, "session_id")
        assert record.session_id == "sess-test"  # type: ignore[attr-defined]


class TestKernelLoggerExceptionStructured:
    def test_emits_record(self) -> None:
        logger, buf = _buf_logger("kernel.kl.exc_structured")
        exc = ValueError("structured exc")
        logger.exception_structured(exc, "oh no")  # type: ignore[attr-defined]
        assert any("oh no" in r.getMessage() for r in buf.buffer)

    def test_exception_chain_in_metadata(self) -> None:
        logger, buf = _buf_logger("kernel.kl.exc_chain")
        exc = ValueError("base error")
        logger.exception_structured(exc)  # type: ignore[attr-defined]
        record = buf.buffer[-1]
        assert hasattr(record, "metadata")
        assert "exception_chain" in record.metadata  # type: ignore[attr-defined]


class TestKernelLoggerAudit:
    def setup_method(self) -> None:
        clear_sinks()

    def teardown_method(self) -> None:
        clear_sinks()

    def test_audit_emits_log_record(self) -> None:
        logger, buf = _buf_logger("kernel.kl.audit")

        from kernel.logging.events import EventSink

        class CS(EventSink):
            def __init__(self) -> None:
                self.received: list[StructuredEvent] = []

            def emit(self, event: StructuredEvent) -> None:
                self.received.append(event)

        sink = CS()
        register_sink(sink)
        logger.audit(  # type: ignore[attr-defined]
            "config.loaded",
            "Configuration was loaded",
            action="read",
            resource="config",
        )
        # Log record emitted.
        assert any("Configuration was loaded" in r.getMessage() for r in buf.buffer)
        # Event dispatched.
        assert len(sink.received) == 1
        assert sink.received[0].event_type == "config.loaded"
        assert sink.received[0].category == EventCategory.AUDIT

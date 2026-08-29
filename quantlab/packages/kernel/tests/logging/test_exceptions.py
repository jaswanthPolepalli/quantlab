"""Tests for kernel.logging.exceptions."""

from __future__ import annotations

import logging
import logging.handlers

import pytest

from kernel.logging.exceptions import log_current_exception, log_exception


def _make_logger(name: str) -> tuple[logging.Logger, logging.handlers.MemoryHandler]:
    buf = logging.handlers.MemoryHandler(capacity=100, flushLevel=logging.CRITICAL)
    logger = logging.getLogger(name)
    logger.addHandler(buf)
    logger.setLevel(logging.DEBUG)
    return logger, buf


class TestLogException:
    def test_emits_record(self) -> None:
        logger, buf = _make_logger("kernel.exc.emit")
        exc = ValueError("test error")
        log_exception(logger, exc, "something went wrong")
        assert len(buf.buffer) == 1
        assert "something went wrong" in buf.buffer[0].getMessage()

    def test_record_has_exception_chain(self) -> None:
        logger, buf = _make_logger("kernel.exc.chain")
        exc = ValueError("root")
        log_exception(logger, exc)
        record = buf.buffer[0]
        assert hasattr(record, "metadata")
        chain = record.metadata["exception_chain"]  # type: ignore[attr-defined]
        assert len(chain) >= 1
        assert chain[0]["type"] == "ValueError"
        assert chain[0]["message"] == "root"

    def test_exception_chain_follows_cause(self) -> None:
        logger, buf = _make_logger("kernel.exc.cause")
        try:
            try:
                raise ValueError("root cause")
            except ValueError as root:
                raise RuntimeError("wrapped") from root
        except RuntimeError as exc:
            log_exception(logger, exc, include_chain=True)

        chain = buf.buffer[0].metadata["exception_chain"]  # type: ignore[attr-defined]
        types = [e["type"] for e in chain]
        assert "RuntimeError" in types
        assert "ValueError" in types

    def test_include_chain_false_only_outermost(self) -> None:
        logger, buf = _make_logger("kernel.exc.single")
        try:
            try:
                raise ValueError("root")
            except ValueError as root:
                raise RuntimeError("outer") from root
        except RuntimeError as exc:
            log_exception(logger, exc, include_chain=False)

        chain = buf.buffer[0].metadata["exception_chain"]  # type: ignore[attr-defined]
        assert len(chain) == 1
        assert chain[0]["type"] == "RuntimeError"

    def test_level_respected(self) -> None:
        logger, buf = _make_logger("kernel.exc.level")
        exc = ValueError("critical")
        log_exception(logger, exc, level=logging.CRITICAL)
        assert buf.buffer[0].levelno == logging.CRITICAL

    def test_metadata_kwargs_included(self) -> None:
        logger, buf = _make_logger("kernel.exc.meta")
        exc = ValueError("with meta")
        log_exception(logger, exc, component="my_service")
        meta = buf.buffer[0].metadata  # type: ignore[attr-defined]
        assert meta["component"] == "my_service"

    def test_exc_info_attached(self) -> None:
        logger, buf = _make_logger("kernel.exc.info")
        exc = ValueError("exc info")
        log_exception(logger, exc)
        record = buf.buffer[0]
        assert record.exc_info is not None
        assert record.exc_info[1] is exc

    def test_exception_with_implicit_context(self) -> None:
        """Exercises __context__ walk when exception has implicit context."""
        logger, buf = _make_logger("kernel.exc.context_chain")
        # Manually set __context__ and leave __suppress_context__ = False.
        outer = RuntimeError("outer")
        inner = ValueError("inner context")
        outer.__context__ = inner
        # __suppress_context__ defaults to False, so chain should walk.
        log_exception(logger, outer, include_chain=True)

        chain = buf.buffer[0].metadata["exception_chain"]  # type: ignore[attr-defined]
        types = [e["type"] for e in chain]
        assert "RuntimeError" in types
        assert "ValueError" in types

    def test_exception_suppresses_context(self) -> None:
        """When __suppress_context__ is True, context walk stops."""
        logger, buf = _make_logger("kernel.exc.suppress_ctx")
        outer = RuntimeError("outer")
        inner = ValueError("suppressed root")
        outer.__context__ = inner
        outer.__suppress_context__ = True
        log_exception(logger, outer, include_chain=True)

        chain = buf.buffer[0].metadata["exception_chain"]  # type: ignore[attr-defined]
        # Only RuntimeError, since context is suppressed.
        assert len(chain) == 1
        assert chain[0]["type"] == "RuntimeError"


class TestLogCurrentException:
    def test_logs_active_exception(self) -> None:
        logger, buf = _make_logger("kernel.curexc.active")
        try:
            raise RuntimeError("active exception")
        except RuntimeError:
            log_current_exception(logger, "caught it")
        assert "caught it" in buf.buffer[0].getMessage()

    def test_raises_outside_handler(self) -> None:
        logger, _ = _make_logger("kernel.curexc.outside")
        with pytest.raises(RuntimeError, match="within an except block"):
            log_current_exception(logger)

    def test_log_current_exception_include_chain_false(self) -> None:
        logger, buf = _make_logger("kernel.curexc.nochain")
        try:
            raise TypeError("type err")
        except TypeError:
            log_current_exception(logger, include_chain=False)
        chain = buf.buffer[0].metadata["exception_chain"]  # type: ignore[attr-defined]
        assert len(chain) == 1

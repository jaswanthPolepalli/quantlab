"""Tests for kernel.logging.timing."""

from __future__ import annotations

import logging
import logging.handlers
import time

import pytest

from kernel.logging.timing import Stopwatch, timed, timed_block


class TestStopwatch:
    def test_stop_returns_positive_ms(self) -> None:
        sw = Stopwatch()
        sw.start()
        time.sleep(0.01)
        elapsed = sw.stop()
        assert elapsed > 0

    def test_elapsed_ms_while_running(self) -> None:
        sw = Stopwatch()
        sw.start()
        elapsed = sw.elapsed_ms
        assert elapsed >= 0

    def test_stop_without_start_raises(self) -> None:
        sw = Stopwatch()
        with pytest.raises(RuntimeError, match="has not been started"):
            sw.stop()

    def test_elapsed_without_start_raises(self) -> None:
        sw = Stopwatch()
        with pytest.raises(RuntimeError, match="has not been started"):
            _ = sw.elapsed_ms

    def test_reset_clears_state(self) -> None:
        sw = Stopwatch()
        sw.start()
        sw.stop()
        sw.reset()
        with pytest.raises(RuntimeError):
            _ = sw.elapsed_ms

    def test_chaining(self) -> None:
        sw = Stopwatch().start()
        assert isinstance(sw, Stopwatch)

    def test_context_manager(self) -> None:
        with Stopwatch() as sw:
            time.sleep(0.005)
        assert sw.elapsed_ms > 0

    def test_start_returns_self(self) -> None:
        sw = Stopwatch()
        result = sw.start()
        assert result is sw

    def test_reset_returns_self(self) -> None:
        sw = Stopwatch()
        result = sw.reset()
        assert result is sw


class TestTimedBlock:
    def _make_memory_logger(
        self, name: str
    ) -> tuple[logging.Logger, logging.handlers.MemoryHandler]:
        buf = logging.handlers.MemoryHandler(capacity=100, flushLevel=logging.CRITICAL)
        logger = logging.getLogger(name)
        logger.addHandler(buf)
        logger.setLevel(logging.DEBUG)
        return logger, buf

    def test_emits_record_with_duration(self) -> None:
        logger, buf = self._make_memory_logger("kernel.timed_block.test1")
        with timed_block("my_op", logger, logging.DEBUG):
            time.sleep(0.005)
        records = [r for r in buf.buffer if "my_op" in r.getMessage()]
        assert len(records) == 1
        assert hasattr(records[0], "duration_ms")
        assert records[0].duration_ms > 0  # type: ignore[attr-defined]

    def test_yields_stopwatch(self) -> None:
        logger, _ = self._make_memory_logger("kernel.timed_block.test2")
        with timed_block("op", logger) as sw:
            assert isinstance(sw, Stopwatch)

    def test_no_logger_does_not_crash(self) -> None:
        with timed_block("silent_op"):
            time.sleep(0.001)

    def test_extra_metadata_in_record(self) -> None:
        logger, buf = self._make_memory_logger("kernel.timed_block.test3")
        with timed_block("op_with_meta", logger, foo="bar"):
            pass
        records = [r for r in buf.buffer if "op_with_meta" in r.getMessage()]
        assert records[0].metadata["foo"] == "bar"  # type: ignore[attr-defined]

    def test_exception_propagates(self) -> None:
        logger, _ = self._make_memory_logger("kernel.timed_block.exc")
        with pytest.raises(ValueError), timed_block("failing_op", logger):
            raise ValueError("intentional")

    def test_level_respected(self) -> None:
        logger, buf = self._make_memory_logger("kernel.timed_block.level")
        logger.setLevel(logging.WARNING)
        buf.setLevel(logging.WARNING)
        with timed_block("op", logger, logging.DEBUG):
            pass
        records = [r for r in buf.buffer if "op" in r.getMessage()]
        assert len(records) == 0


class TestTimedDecorator:
    def _make_memory_logger(
        self, name: str
    ) -> tuple[logging.Logger, logging.handlers.MemoryHandler]:
        buf = logging.handlers.MemoryHandler(capacity=100, flushLevel=logging.CRITICAL)
        logger = logging.getLogger(name)
        logger.addHandler(buf)
        logger.setLevel(logging.DEBUG)
        return logger, buf

    def test_without_arguments(self) -> None:
        _logger, _buf = self._make_memory_logger("kernel.timed.noargs")

        @timed
        def my_func() -> int:
            return 42

        result = my_func()
        assert result == 42

    def test_with_arguments(self) -> None:
        logger, buf = self._make_memory_logger("kernel.timed.withargs")

        @timed(logger=logger, level=logging.DEBUG, operation="custom_op")
        def my_func() -> str:
            return "done"

        result = my_func()
        assert result == "done"
        records = [r for r in buf.buffer if "custom_op" in r.getMessage()]
        assert len(records) == 1

    def test_preserves_function_metadata(self) -> None:
        @timed
        def documented_func() -> None:
            """Docstring."""

        assert documented_func.__name__ == "documented_func"
        assert documented_func.__doc__ == "Docstring."

    def test_emits_timing_record(self) -> None:
        logger, buf = self._make_memory_logger("kernel.timed.emit")

        @timed(logger=logger)
        def counted() -> None:
            time.sleep(0.005)

        counted()
        assert len(buf.buffer) == 1
        assert hasattr(buf.buffer[0], "duration_ms")
        assert buf.buffer[0].duration_ms > 0  # type: ignore[attr-defined]

    def test_exception_still_logs_timing(self) -> None:
        logger, buf = self._make_memory_logger("kernel.timed.exc")

        @timed(logger=logger)
        def failing() -> None:
            raise RuntimeError("boom")

        with pytest.raises(RuntimeError):
            failing()

        assert len(buf.buffer) == 1

    def test_args_and_kwargs_passed_through(self) -> None:
        @timed
        def add(a: int, b: int = 0) -> int:
            return a + b

        assert add(3, b=4) == 7

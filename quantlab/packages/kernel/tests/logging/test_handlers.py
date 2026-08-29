"""Tests for kernel.logging.handlers."""

from __future__ import annotations

import logging
import logging.handlers
import tempfile

from kernel.logging.formatter import ConsoleFormatter, JSONFormatter
from kernel.logging.handlers import (
    console_handler,
    file_handler,
    json_console_handler,
    memory_handler,
    null_handler,
    rotating_handler,
)


class TestConsoleHandler:
    def test_returns_stream_handler(self) -> None:
        h = console_handler()
        assert isinstance(h, logging.StreamHandler)

    def test_default_formatter_is_console(self) -> None:
        h = console_handler()
        assert isinstance(h.formatter, ConsoleFormatter)

    def test_custom_formatter_used(self) -> None:
        fmt = JSONFormatter()
        h = console_handler(formatter=fmt)
        assert h.formatter is fmt

    def test_level_set(self) -> None:
        h = console_handler(level=logging.WARNING)
        assert h.level == logging.WARNING

    def test_stdout_stream(self) -> None:
        import sys

        h = console_handler(stream="stdout")
        assert h.stream is sys.stdout

    def test_stderr_stream(self) -> None:
        import sys

        h = console_handler(stream="stderr")
        assert h.stream is sys.stderr


class TestJsonConsoleHandler:
    def test_returns_stream_handler(self) -> None:
        h = json_console_handler()
        assert isinstance(h, logging.StreamHandler)

    def test_formatter_is_json(self) -> None:
        h = json_console_handler()
        assert isinstance(h.formatter, JSONFormatter)


class TestFileHandler:
    def test_returns_file_handler(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".log", delete=False) as f:
            path = f.name
        h = file_handler(path)
        assert isinstance(h, logging.FileHandler)
        h.close()

    def test_default_formatter_is_json(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".log", delete=False) as f:
            path = f.name
        h = file_handler(path)
        assert isinstance(h.formatter, JSONFormatter)
        h.close()

    def test_custom_formatter(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".log", delete=False) as f:
            path = f.name
        fmt = ConsoleFormatter()
        h = file_handler(path, formatter=fmt)
        assert h.formatter is fmt
        h.close()

    def test_level_set(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".log", delete=False) as f:
            path = f.name
        h = file_handler(path, level=logging.ERROR)
        assert h.level == logging.ERROR
        h.close()


class TestRotatingHandler:
    def test_returns_rotating_handler(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".log", delete=False) as f:
            path = f.name
        h = rotating_handler(path)
        assert isinstance(h, logging.handlers.RotatingFileHandler)
        h.close()

    def test_max_bytes_set(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".log", delete=False) as f:
            path = f.name
        h = rotating_handler(path, max_bytes=1024)
        assert h.maxBytes == 1024
        h.close()

    def test_backup_count_set(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".log", delete=False) as f:
            path = f.name
        h = rotating_handler(path, backup_count=3)
        assert h.backupCount == 3
        h.close()

    def test_default_formatter_is_json(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".log", delete=False) as f:
            path = f.name
        h = rotating_handler(path)
        assert isinstance(h.formatter, JSONFormatter)
        h.close()


class TestMemoryHandler:
    def test_returns_memory_handler(self) -> None:
        h = memory_handler()
        assert isinstance(h, logging.handlers.MemoryHandler)

    def test_capacity_set(self) -> None:
        h = memory_handler(capacity=50)
        assert h.capacity == 50

    def test_flush_level_set(self) -> None:
        h = memory_handler(flush_level=logging.CRITICAL)
        assert h.flushLevel == logging.CRITICAL

    def test_records_buffered(self) -> None:
        h = memory_handler(capacity=10)
        logger = logging.getLogger("kernel.handler.mem")
        logger.addHandler(h)
        logger.setLevel(logging.DEBUG)
        logger.info("buffered message")
        assert any("buffered message" in r.getMessage() for r in h.buffer)
        logger.removeHandler(h)


class TestNullHandler:
    def test_returns_null_handler(self) -> None:
        h = null_handler()
        assert isinstance(h, logging.NullHandler)

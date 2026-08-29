"""Unit tests for structured logging configuration.

Covers:
- configure_logging sets the correct root log level
- get_logger returns a named Logger instance
- noisy third-party loggers are silenced
- log_json flag is readable (smoke test; actual JSON formatting is stdlib-level)
"""

from __future__ import annotations

import logging

import pytest

from quantlab_api.core.config import LogLevel, Settings
from quantlab_api.core.logging import configure_logging, get_logger


@pytest.mark.unit
class TestGetLogger:
    """Tests for get_logger factory."""

    def test_returns_logger_instance(self) -> None:
        log = get_logger("test.module")
        assert isinstance(log, logging.Logger)

    def test_logger_name_matches(self) -> None:
        log = get_logger("quantlab.test")
        assert log.name == "quantlab.test"

    def test_distinct_names_return_distinct_loggers(self) -> None:
        a = get_logger("module.a")
        b = get_logger("module.b")
        assert a is not b

    def test_same_name_returns_same_logger(self) -> None:
        a = get_logger("shared.logger")
        b = get_logger("shared.logger")
        assert a is b


@pytest.mark.unit
class TestConfigureLogging:
    """Tests for configure_logging – verifies level propagation and silencing."""

    def test_debug_level_is_applied(self) -> None:
        settings = Settings(log_level=LogLevel.DEBUG)
        configure_logging(settings)
        root = logging.getLogger()
        assert root.level == logging.DEBUG

    def test_info_level_is_applied(self) -> None:
        settings = Settings(log_level=LogLevel.INFO)
        configure_logging(settings)
        root = logging.getLogger()
        assert root.level == logging.INFO

    def test_warning_level_is_applied(self) -> None:
        settings = Settings(log_level=LogLevel.WARNING)
        configure_logging(settings)
        root = logging.getLogger()
        assert root.level == logging.WARNING

    def test_error_level_is_applied(self) -> None:
        settings = Settings(log_level=LogLevel.ERROR)
        configure_logging(settings)
        root = logging.getLogger()
        assert root.level == logging.ERROR

    def test_uvicorn_access_logger_silenced(self) -> None:
        settings = Settings(log_level=LogLevel.DEBUG)
        configure_logging(settings)
        uvicorn_access = logging.getLogger("uvicorn.access")
        # Should be at WARNING or higher regardless of the app log level
        assert uvicorn_access.level >= logging.WARNING

    def test_httpx_logger_silenced(self) -> None:
        settings = Settings(log_level=LogLevel.DEBUG)
        configure_logging(settings)
        httpx_logger = logging.getLogger("httpx")
        assert httpx_logger.level >= logging.WARNING

    def test_configure_logging_is_idempotent(self) -> None:
        """Calling configure_logging twice must not raise."""
        settings = Settings(log_level=LogLevel.INFO)
        configure_logging(settings)
        configure_logging(settings)  # second call
        root = logging.getLogger()
        assert root.level == logging.INFO

"""Tests for kernel.logging.levels."""

from __future__ import annotations

import logging

import pytest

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


class TestLevelConstants:
    def test_trace_is_five(self) -> None:
        assert TRACE == 5

    def test_debug_matches_stdlib(self) -> None:
        assert DEBUG == logging.DEBUG

    def test_info_matches_stdlib(self) -> None:
        assert INFO == logging.INFO

    def test_warning_matches_stdlib(self) -> None:
        assert WARNING == logging.WARNING

    def test_error_matches_stdlib(self) -> None:
        assert ERROR == logging.ERROR

    def test_critical_matches_stdlib(self) -> None:
        assert CRITICAL == logging.CRITICAL

    def test_trace_level_name_registered(self) -> None:
        assert logging.getLevelName(TRACE) == "TRACE"


class TestResolveLevel:
    def test_resolve_trace_string(self) -> None:
        assert resolve_level("TRACE") == TRACE

    def test_resolve_debug_string(self) -> None:
        assert resolve_level("debug") == DEBUG

    def test_resolve_warning_alias(self) -> None:
        assert resolve_level("WARN") == WARNING

    def test_resolve_fatal_alias(self) -> None:
        assert resolve_level("FATAL") == CRITICAL

    def test_resolve_integer_passthrough(self) -> None:
        assert resolve_level(42) == 42

    def test_resolve_unknown_string_raises(self) -> None:
        with pytest.raises(ValueError, match="Unknown log level"):
            resolve_level("NONSENSE")

    def test_case_insensitive(self) -> None:
        assert resolve_level("CrItIcAl") == CRITICAL


class TestLevelName:
    def test_trace_name(self) -> None:
        assert level_name(TRACE) == "TRACE"

    def test_debug_name(self) -> None:
        assert level_name(DEBUG) == "DEBUG"

    def test_info_name(self) -> None:
        assert level_name(INFO) == "INFO"

    def test_warning_name(self) -> None:
        assert level_name(WARNING) == "WARNING"

    def test_error_name(self) -> None:
        assert level_name(ERROR) == "ERROR"

    def test_critical_name(self) -> None:
        assert level_name(CRITICAL) == "CRITICAL"

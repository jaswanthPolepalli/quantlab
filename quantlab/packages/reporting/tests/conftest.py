"""
Shared pytest fixtures for reporting tests.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from kernel.events import EventDispatcher
from quantlab_reporting import MarkdownReporter, ReportContext


@pytest.fixture
def dispatcher():
    """Fresh EventDispatcher for each test."""
    return EventDispatcher()


@pytest.fixture
def reporter(dispatcher):
    """MarkdownReporter backed by a fresh dispatcher."""
    return MarkdownReporter(dispatcher=dispatcher)


@pytest.fixture
def basic_ctx():
    """A fully populated ReportContext suitable for most tests."""
    return ReportContext(
        rows_processed=100,
        date_range=("2024-01-02T00:00:00", "2024-05-15T00:00:00"),
        missing_counts={"timestamp": 0, "open": 1, "high": 0, "low": 0, "close": 0, "volume": 2},
        feature_name="SimpleMovingAverage",
        feature_column="sma_20",
        feature_window=20,
        feature_rows_with_value=81,
        total_execution_seconds=0.123,
        configuration={"sma_window": 20, "log_level": "INFO", "input_csv": "data/ohlcv.csv"},
        source_path="/data/ohlcv.csv",
        output_path="",
    )


@pytest.fixture
def empty_ctx():
    """A minimal context with zero missing counts and no configuration."""
    return ReportContext(
        rows_processed=0,
        date_range=(None, None),
        missing_counts={},
        feature_name="SimpleMovingAverage",
        feature_column="sma_20",
        feature_window=20,
        feature_rows_with_value=0,
        total_execution_seconds=0.001,
    )

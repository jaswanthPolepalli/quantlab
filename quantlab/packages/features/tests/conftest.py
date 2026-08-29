"""
Shared pytest fixtures for features tests.
"""

from __future__ import annotations

import pandas as pd
import pytest

from kernel.events import EventDispatcher
from quantlab_features import SimpleMovingAverage


@pytest.fixture
def dispatcher():
    """Fresh EventDispatcher for each test."""
    return EventDispatcher()


@pytest.fixture
def sma(dispatcher):
    """SimpleMovingAverage with default window (20)."""
    return SimpleMovingAverage(dispatcher=dispatcher)


@pytest.fixture
def sample_df():
    """100-row OHLCV-style DataFrame for feature tests."""
    import numpy as np

    rng = np.random.default_rng(seed=42)
    n = 100
    close = 150.0 + rng.normal(0, 1, n).cumsum()
    return pd.DataFrame(
        {
            "timestamp": pd.date_range("2024-01-01", periods=n, freq="B"),
            "open": close - rng.uniform(0, 1, n),
            "high": close + rng.uniform(0, 1, n),
            "low": close - rng.uniform(0, 1, n),
            "close": close,
            "volume": rng.integers(1_000_000, 20_000_000, n),
        }
    )


@pytest.fixture
def small_df():
    """5-row DataFrame — fewer rows than the default window."""
    return pd.DataFrame(
        {
            "timestamp": pd.date_range("2024-01-01", periods=5, freq="B"),
            "open": [100.0, 101, 102, 103, 104],
            "high": [105.0, 106, 107, 108, 109],
            "low": [99.0, 100, 101, 102, 103],
            "close": [101.0, 102, 103, 104, 105],
            "volume": [1_000_000] * 5,
        }
    )

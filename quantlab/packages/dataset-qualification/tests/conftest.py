"""
Shared pytest fixtures for dataset-qualification tests.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

# ---------------------------------------------------------------------------
# Path bootstrapping – make kernel importable when running tests directly
# ---------------------------------------------------------------------------

# parents[0] = tests/
# parents[1] = dataset-qualification/
# parents[2] = packages/
# parents[3] = quantlab/  ← workspace root containing all packages
_QUANTLAB_ROOT = Path(__file__).resolve().parents[3]
_PACKAGES_DIR = _QUANTLAB_ROOT / "packages"

for _pkg in ("kernel", "dataset-qualification"):
    _src = _PACKAGES_DIR / _pkg / "src"
    if _src.is_dir() and str(_src) not in sys.path:
        sys.path.insert(0, str(_src))


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def sample_ohlcv_path() -> Path:
    """Path to the RP-001 sample OHLCV CSV fixture."""
    return (
        _QUANTLAB_ROOT
        / "packages"
        / "data-loader"
        / "tests"
        / "fixtures"
        / "sample_ohlcv.csv"
    )


@pytest.fixture()
def rp001_df(sample_ohlcv_path: Path) -> pd.DataFrame:
    """Loaded RP-001 sample OHLCV DataFrame."""
    return pd.read_csv(sample_ohlcv_path)


@pytest.fixture()
def minimal_df() -> pd.DataFrame:
    """Minimal OHLCV DataFrame with 5 rows (below default min_rows)."""
    return pd.DataFrame(
        {
            "timestamp": ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"],
            "open":  [100.0, 101.0, 102.0, 103.0, 104.0],
            "high":  [105.0, 106.0, 107.0, 108.0, 109.0],
            "low":   [99.0,  100.0, 101.0, 102.0, 103.0],
            "close": [102.0, 103.0, 104.0, 105.0, 106.0],
            "volume":[1000,  1100,  1200,  1300,  1400],
        }
    )


@pytest.fixture()
def monotonic_df() -> pd.DataFrame:
    """OHLCV DataFrame with strictly increasing close price (102 rows)."""
    n = 102
    dates = pd.date_range("2024-01-01", periods=n, freq="B")
    close = [100.0 + i * 1.5 for i in range(n)]
    return pd.DataFrame(
        {
            "timestamp": dates.strftime("%Y-%m-%d"),
            "open":   [c - 0.5 for c in close],
            "high":   [c + 1.0 for c in close],
            "low":    [c - 1.0 for c in close],
            "close":  close,
            "volume": [1_000_000] * n,
        }
    )


@pytest.fixture()
def missing_values_df() -> pd.DataFrame:
    """OHLCV DataFrame with 30% NaN cells."""
    import numpy as np

    n = 120
    dates = pd.date_range("2024-01-01", periods=n, freq="B")
    close = list(range(100, 100 + n))
    df = pd.DataFrame(
        {
            "timestamp": dates.strftime("%Y-%m-%d"),
            "open":   [float(c) for c in close],
            "high":   [float(c) + 1 for c in close],
            "low":    [float(c) - 1 for c in close],
            "close":  [float(c) for c in close],
            "volume": [1_000_000] * n,
        }
    )
    rng = np.random.default_rng(42)
    for col in ["open", "high", "low", "close", "volume"]:
        mask = rng.random(n) < 0.30
        df.loc[mask, col] = float("nan")
    return df


@pytest.fixture()
def duplicate_df() -> pd.DataFrame:
    """OHLCV DataFrame with 10% duplicate rows."""
    n = 110
    dates = pd.date_range("2024-01-01", periods=100, freq="B")
    close = list(range(100, 200))
    base = pd.DataFrame(
        {
            "timestamp": dates.strftime("%Y-%m-%d"),
            "open":   [float(c) for c in close],
            "high":   [float(c) + 1 for c in close],
            "low":    [float(c) - 1 for c in close],
            "close":  [float(c) for c in close],
            "volume": [1_000_000] * 100,
        }
    )
    dups = base.head(10).copy()
    return pd.concat([base, dups], ignore_index=True)


@pytest.fixture()
def leakage_df(rp001_df: pd.DataFrame) -> pd.DataFrame:
    """OHLCV DataFrame with a suspiciously named future return column."""
    df = rp001_df.copy()
    df["future_return"] = df["close"].pct_change().shift(-1)
    return df


@pytest.fixture()
def unsorted_df() -> pd.DataFrame:
    """OHLCV DataFrame with out-of-order timestamps (lookahead risk)."""
    n = 60
    dates = pd.date_range("2024-01-01", periods=n, freq="B").strftime("%Y-%m-%d").tolist()
    close = [100.0 + i for i in range(n)]
    df = pd.DataFrame(
        {
            "timestamp": dates,
            "open":   [c - 0.5 for c in close],
            "high":   [c + 1.0 for c in close],
            "low":    [c - 1.0 for c in close],
            "close":  close,
            "volume": [1_000_000] * n,
        }
    )
    # Swap rows 10 and 20 to simulate out-of-order timestamps
    df.loc[10, "timestamp"], df.loc[20, "timestamp"] = (
        df.loc[20, "timestamp"],
        df.loc[10, "timestamp"],
    )
    return df


@pytest.fixture()
def dispatcher():
    """Kernel EventDispatcher instance."""
    from kernel.events import EventDispatcher

    return EventDispatcher()

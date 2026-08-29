"""
RP-001 test fixtures.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

# ---------------------------------------------------------------------------
# Ensure all quantlab packages are importable in test context
# ---------------------------------------------------------------------------

_WORKSPACE_ROOT = Path(__file__).resolve().parents[3]  # quantlab/
_PACKAGES_DIR = _WORKSPACE_ROOT / "packages"

for _pkg in (
    "kernel",
    "data-loader",
    "features",
    "experiment-engine",
    "evidence-store",
    "validation-engine",
    "research-workspace",
):
    _src = _PACKAGES_DIR / _pkg / "src"
    if _src.is_dir() and str(_src) not in sys.path:
        sys.path.insert(0, str(_src))

# Also add RP-001 root so run_research is importable
_RP001_ROOT = Path(__file__).resolve().parents[1]
if str(_RP001_ROOT) not in sys.path:
    sys.path.insert(0, str(_RP001_ROOT))


# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

FIXTURE_CSV = (
    _WORKSPACE_ROOT
    / "packages"
    / "data-loader"
    / "tests"
    / "fixtures"
    / "sample_ohlcv.csv"
)


@pytest.fixture(scope="session")
def sample_csv_path() -> Path:
    """Absolute path to the sample OHLCV CSV fixture."""
    assert FIXTURE_CSV.exists(), f"Fixture CSV not found: {FIXTURE_CSV}"
    return FIXTURE_CSV


@pytest.fixture(scope="session")
def sample_ohlcv_df(sample_csv_path: Path) -> pd.DataFrame:
    """Load the sample OHLCV CSV as a DataFrame (session-scoped)."""
    df = pd.read_csv(sample_csv_path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


@pytest.fixture()
def dispatcher():
    """A fresh EventDispatcher for each test."""
    from kernel.events import EventDispatcher

    return EventDispatcher()


@pytest.fixture()
def loaded_dataset(sample_csv_path: Path, dispatcher):
    """A fully-loaded Dataset from the sample CSV."""
    from quantlab_data_loader import CSVLoader

    loader = CSVLoader(dispatcher=dispatcher, missing_value_strategy="ignore")
    return loader.load(str(sample_csv_path))


@pytest.fixture()
def enriched_df(loaded_dataset, dispatcher):
    """DataFrame with SMA-20 and SMA-50 columns added."""
    from quantlab_features import SimpleMovingAverage
    from run_research import _compute_crossover_signal

    sma20 = SimpleMovingAverage(dispatcher=dispatcher, window=20)
    sma50 = SimpleMovingAverage(dispatcher=dispatcher, window=50)
    df = sma20.compute(loaded_dataset.dataframe)
    df = sma50.compute(df)
    df = _compute_crossover_signal(df)
    return df


@pytest.fixture()
def evidence_root(tmp_path: Path) -> Path:
    """A temporary directory to use as evidence store root."""
    ev = tmp_path / "evidence"
    ev.mkdir()
    return ev


@pytest.fixture()
def workspace(evidence_root: Path, dispatcher):
    """A fresh ResearchWorkspace backed by a temp evidence directory."""
    from quantlab_research import ResearchWorkspace

    return ResearchWorkspace(str(evidence_root), dispatcher=dispatcher)

"""
Shared pytest fixtures for data-loader tests.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from kernel.events import EventDispatcher
from quantlab_data_loader import CSVLoader

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def fixtures_dir() -> Path:
    """Return the path to the test fixtures directory."""
    return FIXTURES_DIR


@pytest.fixture
def sample_csv(fixtures_dir: Path) -> Path:
    """Path to the valid 100-row OHLCV CSV fixture."""
    return fixtures_dir / "sample_ohlcv.csv"


@pytest.fixture
def missing_csv(fixtures_dir: Path) -> Path:
    """Path to the CSV with missing values in each column."""
    return fixtures_dir / "missing_values.csv"


@pytest.fixture
def bad_schema_csv(fixtures_dir: Path) -> Path:
    """Path to the CSV with an invalid schema."""
    return fixtures_dir / "bad_schema.csv"


@pytest.fixture
def dispatcher() -> EventDispatcher:
    """Fresh EventDispatcher for each test."""
    return EventDispatcher()


@pytest.fixture
def loader(dispatcher: EventDispatcher) -> CSVLoader:
    """CSVLoader with 'ignore' strategy (default)."""
    return CSVLoader(dispatcher=dispatcher)

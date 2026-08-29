"""
Unit tests for quantlab_features.sma.SimpleMovingAverage.

Coverage targets
----------------
- Correct SMA computation (known values)
- Output column naming convention
- Dataframe immutability (original not modified)
- Window = 1 edge case
- Window > rows (all NaN)
- Missing 'close' column → FeatureException
- Invalid window → ValueError
- Event publication (feature.calculated / feature.failed)
- Logging (no crashes)
"""

from __future__ import annotations

import pandas as pd
import pytest

from kernel.events import EventDispatcher
from quantlab_features import FeatureException, SimpleMovingAverage
from quantlab_features.sma import (
    DEFAULT_WINDOW,
    EVENT_FEATURE_CALCULATED,
    EVENT_FEATURE_FAILED,
)


# ===========================================================================
# Helpers
# ===========================================================================


def _record_events(dispatcher: EventDispatcher) -> list:
    received: list = []
    dispatcher.subscribe("*", received.append)
    return received


# ===========================================================================
# Construction
# ===========================================================================


class TestSimpleMovingAverageConstruction:
    def test_default_window(self, dispatcher: EventDispatcher) -> None:
        sma = SimpleMovingAverage(dispatcher=dispatcher)
        assert sma.window == DEFAULT_WINDOW

    def test_custom_window(self, dispatcher: EventDispatcher) -> None:
        sma = SimpleMovingAverage(dispatcher=dispatcher, window=5)
        assert sma.window == 5

    def test_output_column_name(self, dispatcher: EventDispatcher) -> None:
        sma = SimpleMovingAverage(dispatcher=dispatcher, window=10)
        assert sma.output_column == "sma_10"

    def test_zero_window_raises(self, dispatcher: EventDispatcher) -> None:
        with pytest.raises(ValueError, match="window"):
            SimpleMovingAverage(dispatcher=dispatcher, window=0)

    def test_negative_window_raises(self, dispatcher: EventDispatcher) -> None:
        with pytest.raises(ValueError, match="window"):
            SimpleMovingAverage(dispatcher=dispatcher, window=-5)


# ===========================================================================
# Computation correctness
# ===========================================================================


class TestSimpleMovingAverageComputation:
    """Verify mathematical correctness of the SMA calculation."""

    def test_returns_dataframe(self, sma: SimpleMovingAverage, sample_df: pd.DataFrame) -> None:
        result = sma.compute(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_output_column_present(
        self, sma: SimpleMovingAverage, sample_df: pd.DataFrame
    ) -> None:
        result = sma.compute(sample_df)
        assert sma.output_column in result.columns

    def test_original_df_not_mutated(
        self, sma: SimpleMovingAverage, sample_df: pd.DataFrame
    ) -> None:
        original_cols = list(sample_df.columns)
        sma.compute(sample_df)
        assert list(sample_df.columns) == original_cols

    def test_leading_nans_for_default_window(
        self, sma: SimpleMovingAverage, sample_df: pd.DataFrame
    ) -> None:
        result = sma.compute(sample_df)
        assert result[sma.output_column].iloc[: sma.window - 1].isna().all()

    def test_no_trailing_nans(
        self, sma: SimpleMovingAverage, sample_df: pd.DataFrame
    ) -> None:
        result = sma.compute(sample_df)
        assert result[sma.output_column].iloc[sma.window - 1 :].notna().all()

    def test_known_value_window_3(self, dispatcher: EventDispatcher) -> None:
        """Verify against a manually calculated SMA(3)."""
        df = pd.DataFrame({"close": [10.0, 20.0, 30.0, 40.0, 50.0]})
        sma = SimpleMovingAverage(dispatcher=dispatcher, window=3)
        result = sma.compute(df)
        col = sma.output_column
        assert pd.isna(result[col].iloc[0])
        assert pd.isna(result[col].iloc[1])
        assert result[col].iloc[2] == pytest.approx(20.0)
        assert result[col].iloc[3] == pytest.approx(30.0)
        assert result[col].iloc[4] == pytest.approx(40.0)

    def test_window_1_equals_close(self, dispatcher: EventDispatcher) -> None:
        """Window=1 SMA must equal the close price for every row."""
        df = pd.DataFrame({"close": [10.0, 20.0, 30.0, 40.0]})
        sma = SimpleMovingAverage(dispatcher=dispatcher, window=1)
        result = sma.compute(df)
        pd.testing.assert_series_equal(
            result[sma.output_column].reset_index(drop=True),
            df["close"].reset_index(drop=True),
            check_names=False,
        )

    def test_window_larger_than_rows_all_nan(
        self, dispatcher: EventDispatcher, small_df: pd.DataFrame
    ) -> None:
        """When window > len(df), all SMA values must be NaN."""
        sma = SimpleMovingAverage(dispatcher=dispatcher, window=10)
        result = sma.compute(small_df)
        assert result[sma.output_column].isna().all()

    def test_original_columns_preserved(
        self, sma: SimpleMovingAverage, sample_df: pd.DataFrame
    ) -> None:
        original_cols = set(sample_df.columns)
        result = sma.compute(sample_df)
        assert original_cols.issubset(set(result.columns))

    def test_row_count_unchanged(
        self, sma: SimpleMovingAverage, sample_df: pd.DataFrame
    ) -> None:
        result = sma.compute(sample_df)
        assert len(result) == len(sample_df)


# ===========================================================================
# Error cases
# ===========================================================================


class TestSimpleMovingAverageErrors:
    def test_missing_close_column_raises(self, sma: SimpleMovingAverage) -> None:
        df = pd.DataFrame({"price": [1.0, 2.0, 3.0]})
        with pytest.raises(FeatureException, match="close"):
            sma.compute(df)

    def test_feature_exception_is_exception(self, sma: SimpleMovingAverage) -> None:
        df = pd.DataFrame({"price": [1.0, 2.0]})
        with pytest.raises(Exception):
            sma.compute(df)


# ===========================================================================
# Event publication tests
# ===========================================================================


class TestSimpleMovingAverageEvents:
    def test_feature_calculated_event_published(
        self, dispatcher: EventDispatcher, sample_df: pd.DataFrame
    ) -> None:
        events = _record_events(dispatcher)
        sma = SimpleMovingAverage(dispatcher=dispatcher)
        sma.compute(sample_df)
        event_types = [e.event_type for e in events]
        assert EVENT_FEATURE_CALCULATED in event_types

    def test_feature_calculated_payload(
        self, dispatcher: EventDispatcher, sample_df: pd.DataFrame
    ) -> None:
        events = _record_events(dispatcher)
        sma = SimpleMovingAverage(dispatcher=dispatcher, window=5)
        sma.compute(sample_df)
        calc_event = next(e for e in events if e.event_type == EVENT_FEATURE_CALCULATED)
        assert calc_event.payload["window"] == 5
        assert calc_event.payload["feature"] == "SimpleMovingAverage"
        assert "duration_seconds" in calc_event.payload

    def test_feature_failed_event_on_missing_column(
        self, dispatcher: EventDispatcher
    ) -> None:
        events = _record_events(dispatcher)
        sma = SimpleMovingAverage(dispatcher=dispatcher)
        df = pd.DataFrame({"price": [1.0, 2.0]})
        with pytest.raises(FeatureException):
            sma.compute(df)
        event_types = [e.event_type for e in events]
        assert EVENT_FEATURE_FAILED in event_types

    def test_event_source_contains_class_name(
        self, dispatcher: EventDispatcher, sample_df: pd.DataFrame
    ) -> None:
        events = _record_events(dispatcher)
        sma = SimpleMovingAverage(dispatcher=dispatcher)
        sma.compute(sample_df)
        calc = next(e for e in events if e.event_type == EVENT_FEATURE_CALCULATED)
        assert "SimpleMovingAverage" in calc.source


# ===========================================================================
# Integration: compute on real CSV data
# ===========================================================================


class TestSimpleMovingAverageIntegration:
    """Use the actual sample CSV via CSVLoader + SMA together."""

    def test_sma_on_csv_data(self, dispatcher: EventDispatcher) -> None:
        from pathlib import Path

        from quantlab_data_loader import CSVLoader

        fixtures = Path(__file__).parent.parent.parent / "data-loader" / "tests" / "fixtures"
        loader = CSVLoader(dispatcher=dispatcher)
        dataset = loader.load(fixtures / "sample_ohlcv.csv")

        sma = SimpleMovingAverage(dispatcher=dispatcher, window=20)
        result = sma.compute(dataset.dataframe)

        assert sma.output_column in result.columns
        n = len(dataset.dataframe)
        expected_valid = max(0, n - 20 + 1)
        assert int(result[sma.output_column].notna().sum()) == expected_valid

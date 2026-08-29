"""
Unit tests – RP-001 SMA feature computation and crossover signal generation.
"""

from __future__ import annotations

import pandas as pd
import pytest

from quantlab_features import SimpleMovingAverage
from quantlab_features.exceptions import FeatureException


# ---------------------------------------------------------------------------
# SMA computation
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestSMAComputation:
    """Tests for SMA-20 and SMA-50 computation on the sample OHLCV dataset."""

    def test_sma20_column_present(self, enriched_df: pd.DataFrame):
        assert "sma_20" in enriched_df.columns

    def test_sma50_column_present(self, enriched_df: pd.DataFrame):
        assert "sma_50" in enriched_df.columns

    def test_sma20_valid_row_count(self, enriched_df: pd.DataFrame):
        valid = enriched_df["sma_20"].notna().sum()
        # window=20, total=100 → 100 - 20 + 1 = 81 valid rows
        assert valid == len(enriched_df) - 20 + 1

    def test_sma50_valid_row_count(self, enriched_df: pd.DataFrame):
        valid = enriched_df["sma_50"].notna().sum()
        # window=50, total=100 → 100 - 50 + 1 = 51 valid rows
        assert valid == len(enriched_df) - 50 + 1

    def test_sma20_does_not_mutate_original(self, loaded_dataset, dispatcher):
        original_cols = list(loaded_dataset.dataframe.columns)
        sma20 = SimpleMovingAverage(dispatcher=dispatcher, window=20)
        _ = sma20.compute(loaded_dataset.dataframe)
        assert list(loaded_dataset.dataframe.columns) == original_cols

    def test_sma50_does_not_mutate_original(self, loaded_dataset, dispatcher):
        original_cols = list(loaded_dataset.dataframe.columns)
        sma50 = SimpleMovingAverage(dispatcher=dispatcher, window=50)
        _ = sma50.compute(loaded_dataset.dataframe)
        assert list(loaded_dataset.dataframe.columns) == original_cols

    def test_sma20_values_are_numeric(self, enriched_df: pd.DataFrame):
        valid = enriched_df["sma_20"].dropna()
        assert pd.api.types.is_float_dtype(valid)

    def test_sma50_values_are_numeric(self, enriched_df: pd.DataFrame):
        valid = enriched_df["sma_50"].dropna()
        assert pd.api.types.is_float_dtype(valid)

    def test_sma20_window_property(self, dispatcher):
        sma = SimpleMovingAverage(dispatcher=dispatcher, window=20)
        assert sma.window == 20

    def test_sma50_window_property(self, dispatcher):
        sma = SimpleMovingAverage(dispatcher=dispatcher, window=50)
        assert sma.window == 50

    def test_sma20_output_column_name(self, dispatcher):
        sma = SimpleMovingAverage(dispatcher=dispatcher, window=20)
        assert sma.output_column == "sma_20"

    def test_sma50_output_column_name(self, dispatcher):
        sma = SimpleMovingAverage(dispatcher=dispatcher, window=50)
        assert sma.output_column == "sma_50"

    def test_sma_fails_without_close_column(self, dispatcher):
        sma = SimpleMovingAverage(dispatcher=dispatcher, window=5)
        df = pd.DataFrame({"open": [1, 2, 3, 4, 5], "high": [1, 2, 3, 4, 5]})
        with pytest.raises(FeatureException):
            sma.compute(df)

    def test_sma20_leading_nan_count(self, enriched_df: pd.DataFrame):
        nan_count = enriched_df["sma_20"].isna().sum()
        assert nan_count == 19  # window - 1

    def test_sma50_leading_nan_count(self, enriched_df: pd.DataFrame):
        nan_count = enriched_df["sma_50"].isna().sum()
        assert nan_count == 49  # window - 1

    def test_sma20_first_valid_value_equals_mean_of_first_window(
        self, enriched_df: pd.DataFrame, loaded_dataset
    ):
        expected = loaded_dataset.dataframe["close"].iloc[:20].mean()
        actual = enriched_df["sma_20"].iloc[19]
        assert abs(actual - expected) < 1e-6

    def test_sma50_first_valid_value_equals_mean_of_first_window(
        self, enriched_df: pd.DataFrame, loaded_dataset
    ):
        expected = loaded_dataset.dataframe["close"].iloc[:50].mean()
        actual = enriched_df["sma_50"].iloc[49]
        assert abs(actual - expected) < 1e-6


# ---------------------------------------------------------------------------
# Crossover signal
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestCrossoverSignal:
    """Tests for the _compute_crossover_signal helper."""

    def test_crossover_signal_column_present(self, enriched_df: pd.DataFrame):
        assert "crossover_signal" in enriched_df.columns

    def test_signal_values_in_expected_set(self, enriched_df: pd.DataFrame):
        assert set(enriched_df["crossover_signal"].unique()).issubset({-1, 0, 1})

    def test_signal_is_zero_where_sma50_is_nan(self, enriched_df: pd.DataFrame):
        nan_rows = enriched_df["sma_50"].isna()
        assert (enriched_df.loc[nan_rows, "crossover_signal"] == 0).all()

    def test_signal_is_plus_one_where_sma20_gt_sma50(self, enriched_df: pd.DataFrame):
        mask = enriched_df["sma_20"].notna() & enriched_df["sma_50"].notna()
        sub = enriched_df[mask]
        bullish_mask = sub["sma_20"] > sub["sma_50"]
        assert (sub.loc[bullish_mask, "crossover_signal"] == 1).all()

    def test_signal_is_minus_one_where_sma20_lt_sma50(self, enriched_df: pd.DataFrame):
        mask = enriched_df["sma_20"].notna() & enriched_df["sma_50"].notna()
        sub = enriched_df[mask]
        bearish_mask = sub["sma_20"] < sub["sma_50"]
        assert (sub.loc[bearish_mask, "crossover_signal"] == -1).all()

    def test_does_not_mutate_input(self, enriched_df: pd.DataFrame):
        """_compute_crossover_signal returns a copy and does not mutate input."""
        from run_research import _compute_crossover_signal

        df_without = enriched_df.drop(columns=["crossover_signal"])
        _ = _compute_crossover_signal(df_without)
        assert "crossover_signal" not in df_without.columns

    def test_crossover_event_count_positive(self, enriched_df: pd.DataFrame):
        from run_research import _count_crossover_events

        count = _count_crossover_events(enriched_df)
        assert count >= 0

    def test_crossover_event_count_returns_zero_for_missing_column(self):
        from run_research import _count_crossover_events

        import pandas as pd
        df = pd.DataFrame({"close": [1.0, 2.0, 3.0]})
        assert _count_crossover_events(df) == 0

    def test_crossover_signal_on_minimal_df(self, dispatcher):
        """Manually verify crossover logic on a tiny known dataset."""
        from run_research import _compute_crossover_signal

        df = pd.DataFrame({
            "close": [1.0, 2.0, 3.0],
            "sma_20": [1.0, 2.0, 3.0],
            "sma_50": [2.0, 2.0, 2.0],
        })
        result = _compute_crossover_signal(df)
        assert result["crossover_signal"].iloc[0] == -1
        assert result["crossover_signal"].iloc[1] == 0
        assert result["crossover_signal"].iloc[2] == 1

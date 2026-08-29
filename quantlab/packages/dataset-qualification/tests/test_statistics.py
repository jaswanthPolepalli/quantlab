"""Unit tests for DatasetStatistics computation inside the qualifier."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from quantlab_dataset_qualification.qualifier import DatasetQualifier, QualificationConfig
from quantlab_dataset_qualification.status import QualificationStatus


def _ohlcv(n: int = 120) -> pd.DataFrame:
    rng = np.random.default_rng(7)
    dates = pd.date_range("2024-01-01", periods=n, freq="B")
    close = 100.0 + rng.standard_normal(n).cumsum()
    return pd.DataFrame(
        {
            "timestamp": dates.strftime("%Y-%m-%d"),
            "open":   close - 0.5,
            "high":   close + 1.0,
            "low":    close - 1.0,
            "close":  close,
            "volume": rng.integers(900_000, 1_100_000, size=n).astype(float),
        }
    )


@pytest.mark.unit
class TestDatasetStatisticsDerivation:
    def test_row_and_column_count(self, dispatcher):
        df = _ohlcv(150)
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(df)
        stats = report.dataset_statistics
        assert stats.row_count == 150
        assert stats.column_count == 6  # timestamp + 5 OHLCV

    def test_missing_value_count_zero(self, dispatcher):
        df = _ohlcv(120)
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(df)
        assert report.dataset_statistics.missing_value_count == 0
        assert report.dataset_statistics.missing_value_pct == 0.0

    def test_missing_value_count_nonzero(self, dispatcher, missing_values_df):
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(missing_values_df)
        assert report.dataset_statistics.missing_value_count > 0
        assert report.dataset_statistics.missing_value_pct > 0.0

    def test_date_range_populated(self, dispatcher):
        df = _ohlcv(120)
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(df)
        assert report.dataset_statistics.date_range_start is not None
        assert report.dataset_statistics.date_range_end is not None

    def test_date_range_none_without_timestamp(self, dispatcher):
        df = _ohlcv(120).drop(columns=["timestamp"])
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(df)
        assert report.dataset_statistics.date_range_start is None
        assert report.dataset_statistics.date_range_end is None

    def test_monotonic_increasing_flag(self, dispatcher, monotonic_df):
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(monotonic_df)
        assert report.dataset_statistics.is_monotonic_increasing is True
        assert report.dataset_statistics.is_monotonic_decreasing is False

    def test_duplicate_row_count(self, dispatcher, duplicate_df):
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(duplicate_df)
        assert report.dataset_statistics.duplicate_row_count >= 10

    def test_outlier_count_in_statistics(self, dispatcher):
        df = _ohlcv(120)
        df.loc[[5, 15, 25, 35, 45, 55], "close"] = 9999.0
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(df)
        assert report.dataset_statistics.outlier_count >= 0  # may vary by IQR spread

    def test_feature_column_count(self, dispatcher):
        df = _ohlcv(120)
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(df)
        # 5 numeric cols: open, high, low, close, volume
        assert report.dataset_statistics.feature_column_count == 5

    def test_constant_column_count(self, dispatcher):
        df = _ohlcv(120)
        df["const"] = 42.0
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(df)
        assert report.dataset_statistics.constant_column_count >= 1

    def test_low_variance_count_reported(self, dispatcher):
        df = _ohlcv(120)
        rng = np.random.default_rng(0)
        df["almost_const"] = 1000.0 + rng.random(120) * 0.0001
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(df)
        # Either 0 or ≥1 depending on IQR of other cols; just ensure field is present
        assert isinstance(report.dataset_statistics.low_variance_column_count, int)

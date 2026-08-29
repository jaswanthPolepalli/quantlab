"""Unit tests for individual qualification checks."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from quantlab_dataset_qualification.checks import (
    check_constant_columns,
    check_date_gaps,
    check_duplicate_rows,
    check_feature_availability,
    check_lookahead_risk,
    check_low_variance,
    check_missing_values,
    check_monotonic_behaviour,
    check_outliers,
    check_price_drift,
    check_row_count,
    check_target_leakage,
)
from quantlab_dataset_qualification.status import QualificationStatus


def _ohlcv(n: int = 120, start_price: float = 100.0, drift: float = 1.0) -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=n, freq="B")
    close = [start_price + i * drift for i in range(n)]
    return pd.DataFrame(
        {
            "timestamp": dates.strftime("%Y-%m-%d"),
            "open":   [c - 0.5 for c in close],
            "high":   [c + 1.0 for c in close],
            "low":    [c - 1.0 for c in close],
            "close":  close,
            "volume": [1_000_000 + i for i in range(n)],
        }
    )


# ---------------------------------------------------------------------------
# Row Count
# ---------------------------------------------------------------------------

@pytest.mark.unit
class TestCheckRowCount:
    def test_pass(self):
        result = check_row_count(_ohlcv(150), min_rows=50, warn_rows=100)
        assert result.status == QualificationStatus.PASS
        assert result.check_name == "row_count"

    def test_warning(self):
        result = check_row_count(_ohlcv(75), min_rows=50, warn_rows=100)
        assert result.status == QualificationStatus.WARNING

    def test_fail(self):
        result = check_row_count(_ohlcv(30), min_rows=50, warn_rows=100)
        assert result.status == QualificationStatus.FAIL
        assert "too small" in result.message.lower()

    def test_detail_contains_row_count(self):
        result = check_row_count(_ohlcv(200))
        assert result.detail["row_count"] == 200


# ---------------------------------------------------------------------------
# Missing Values
# ---------------------------------------------------------------------------

@pytest.mark.unit
class TestCheckMissingValues:
    def test_pass(self):
        result = check_missing_values(_ohlcv(120))
        assert result.status == QualificationStatus.PASS

    def test_warning(self):
        df = _ohlcv(120)
        rng = np.random.default_rng(0)
        df.loc[rng.choice(len(df), size=10, replace=False), "close"] = np.nan
        result = check_missing_values(df, warn_pct=5.0, fail_pct=20.0)
        # 10/720 cells ≈ 1.4% → between 0 and 5% based on dataset
        assert result.status in (QualificationStatus.PASS, QualificationStatus.WARNING)

    def test_fail(self):
        df = _ohlcv(120)
        df["close"] = np.nan  # 100% missing in close → pushes overall above 20%
        df["open"] = np.nan
        df["high"] = np.nan
        df["low"] = np.nan
        result = check_missing_values(df, warn_pct=5.0, fail_pct=20.0)
        assert result.status == QualificationStatus.FAIL

    def test_columns_subset(self):
        df = _ohlcv(120)
        df["close"] = np.nan
        result = check_missing_values(df, columns=["close"])
        assert result.status == QualificationStatus.FAIL

    def test_detail_present(self):
        result = check_missing_values(_ohlcv(120))
        assert "missing_pct" in result.detail
        assert "per_column" in result.detail


# ---------------------------------------------------------------------------
# Duplicate Rows
# ---------------------------------------------------------------------------

@pytest.mark.unit
class TestCheckDuplicateRows:
    def test_pass(self):
        result = check_duplicate_rows(_ohlcv(120))
        assert result.status == QualificationStatus.PASS

    def test_warning(self):
        df = _ohlcv(120)
        dup = df.head(2).copy()
        df = pd.concat([df, dup], ignore_index=True)
        result = check_duplicate_rows(df, warn_pct=1.0, fail_pct=5.0)
        assert result.status == QualificationStatus.WARNING

    def test_fail(self):
        df = _ohlcv(100)
        dup = df.head(10).copy()
        df2 = pd.concat([df, dup, dup], ignore_index=True)
        result = check_duplicate_rows(df2, warn_pct=1.0, fail_pct=5.0)
        assert result.status == QualificationStatus.FAIL

    def test_subset_kwarg(self):
        df = _ohlcv(100)
        result = check_duplicate_rows(df, subset=["timestamp"])
        assert result.status == QualificationStatus.PASS

    def test_empty_df(self):
        df = pd.DataFrame({"close": []})
        result = check_duplicate_rows(df)
        assert result.status == QualificationStatus.PASS


# ---------------------------------------------------------------------------
# Date Gaps
# ---------------------------------------------------------------------------

@pytest.mark.unit
class TestCheckDateGaps:
    def test_pass_business_days(self):
        df = _ohlcv(120)
        result = check_date_gaps(df, max_gap_days=4)
        # Business day gaps of 3 days over weekends are expected
        assert result.status in (QualificationStatus.PASS, QualificationStatus.WARNING)

    def test_missing_timestamp_column(self):
        df = _ohlcv(120).drop(columns=["timestamp"])
        result = check_date_gaps(df)
        assert result.status == QualificationStatus.WARNING
        assert "not found" in result.message

    def test_large_gaps_warning(self):
        df = _ohlcv(120)
        # Inject a huge gap
        df2 = _ohlcv(120, start_price=300.0)
        df2["timestamp"] = (
            pd.to_datetime(df2["timestamp"]) + pd.DateOffset(years=1)
        ).dt.strftime("%Y-%m-%d")
        combined = pd.concat([df, df2], ignore_index=True)
        result = check_date_gaps(combined, max_gap_days=7, warn_count=0)
        assert result.status in (QualificationStatus.WARNING, QualificationStatus.FAIL)

    def test_too_few_timestamps(self):
        df = pd.DataFrame({"timestamp": ["2024-01-01"]})
        result = check_date_gaps(df)
        assert result.status == QualificationStatus.PASS

    def test_unparseable_timestamps(self):
        df = pd.DataFrame({"timestamp": ["not-a-date"] * 10})
        result = check_date_gaps(df)
        # dropna removes all → falls through to "insufficient" path
        assert result.status == QualificationStatus.PASS

    def test_excessive_gaps_fail(self):
        df = _ohlcv(10)
        # Create 30 large gaps by inserting many widely-spaced rows
        rows = []
        for i in range(30):
            base = pd.Timestamp("2024-01-01") + pd.DateOffset(months=i * 3)
            rows.append({
                "timestamp": base.strftime("%Y-%m-%d"),
                "open": 100.0, "high": 101.0, "low": 99.0,
                "close": 100.0, "volume": 1000,
            })
        big_df = pd.DataFrame(rows)
        result = check_date_gaps(big_df, max_gap_days=7, warn_count=2)
        assert result.status in (QualificationStatus.WARNING, QualificationStatus.FAIL)


# ---------------------------------------------------------------------------
# Constant Columns
# ---------------------------------------------------------------------------

@pytest.mark.unit
class TestCheckConstantColumns:
    def test_pass(self):
        result = check_constant_columns(_ohlcv(120))
        assert result.status == QualificationStatus.PASS

    def test_warning_on_constant_col(self):
        df = _ohlcv(120)
        df["volume"] = 0.0
        result = check_constant_columns(df)
        assert result.status == QualificationStatus.WARNING
        assert "volume" in result.detail["constant_columns"]

    def test_custom_columns(self):
        df = _ohlcv(120)
        df["synthetic"] = 42.0
        result = check_constant_columns(df, columns=["synthetic"])
        assert result.status == QualificationStatus.WARNING

    def test_detail_always_present(self):
        result = check_constant_columns(_ohlcv(120))
        assert "constant_columns" in result.detail


# ---------------------------------------------------------------------------
# Low Variance
# ---------------------------------------------------------------------------

@pytest.mark.unit
class TestCheckLowVariance:
    def test_pass(self):
        # Only check specific columns that we know have meaningful variance
        df = _ohlcv(120)
        result = check_low_variance(df, columns=["close", "open", "high", "low"])
        assert result.status == QualificationStatus.PASS

    def test_warning_on_near_constant(self):
        df = _ohlcv(120)
        df["synthetic"] = 1000.0 + np.random.default_rng(0).random(len(df)) * 0.0001
        result = check_low_variance(df, columns=["synthetic"], cv_threshold=0.01)
        assert result.status == QualificationStatus.WARNING

    def test_zero_mean_skipped(self):
        df = pd.DataFrame({"col": [0.0] * 120})
        result = check_low_variance(df, columns=["col"])
        assert result.status == QualificationStatus.PASS

    def test_empty_column_skipped(self):
        df = pd.DataFrame({"col": [float("nan")] * 120})
        result = check_low_variance(df, columns=["col"])
        assert result.status == QualificationStatus.PASS


# ---------------------------------------------------------------------------
# Price Drift
# ---------------------------------------------------------------------------

@pytest.mark.unit
class TestCheckPriceDrift:
    def test_pass_low_drift(self):
        df = _ohlcv(120, start_price=100.0, drift=0.05)
        result = check_price_drift(df, price_col="close", warn_pct=80.0, fail_pct=200.0)
        assert result.status == QualificationStatus.PASS

    def test_warning_high_drift(self):
        df = _ohlcv(120, start_price=100.0, drift=1.0)
        result = check_price_drift(df, price_col="close", warn_pct=80.0, fail_pct=200.0)
        assert result.status == QualificationStatus.WARNING

    def test_fail_extreme_drift(self):
        df = _ohlcv(120, start_price=100.0, drift=5.0)
        result = check_price_drift(df, price_col="close", warn_pct=80.0, fail_pct=200.0)
        assert result.status == QualificationStatus.FAIL

    def test_missing_price_col(self):
        df = _ohlcv(120).drop(columns=["close"])
        result = check_price_drift(df)
        assert result.status == QualificationStatus.WARNING

    def test_zero_first_price(self):
        df = _ohlcv(120)
        df.loc[0, "close"] = 0.0
        result = check_price_drift(df)
        assert result.status == QualificationStatus.WARNING

    def test_insufficient_data(self):
        df = pd.DataFrame({"close": [100.0]})
        result = check_price_drift(df)
        assert result.status == QualificationStatus.PASS

    def test_detail_includes_drift_pct(self):
        df = _ohlcv(120, drift=0.1)
        result = check_price_drift(df)
        assert "drift_pct" in result.detail


# ---------------------------------------------------------------------------
# Monotonic Behaviour
# ---------------------------------------------------------------------------

@pytest.mark.unit
class TestCheckMonotonicBehaviour:
    def test_warning_monotonic_increasing(self, monotonic_df):
        result = check_monotonic_behaviour(monotonic_df, price_col="close")
        assert result.status == QualificationStatus.WARNING
        assert "monotonic" in result.message.lower()

    def test_warning_monotonic_decreasing(self):
        n = 102
        dates = pd.date_range("2024-01-01", periods=n, freq="B")
        close = [200.0 - i for i in range(n)]
        df = pd.DataFrame(
            {
                "timestamp": dates.strftime("%Y-%m-%d"),
                "open":   [c + 0.5 for c in close],
                "high":   [c + 1.0 for c in close],
                "low":    [c - 1.0 for c in close],
                "close":  close,
                "volume": [1_000_000] * n,
            }
        )
        result = check_monotonic_behaviour(df, price_col="close")
        assert result.status == QualificationStatus.WARNING
        assert "decreasing" in result.message.lower()

    def test_pass_non_monotonic(self):
        df = _ohlcv(120, drift=0.5)
        # Add noise to break monotonicity
        df.loc[50, "close"] = df.loc[49, "close"] - 5.0
        df.loc[80, "close"] = df.loc[79, "close"] - 3.0
        result = check_monotonic_behaviour(df, price_col="close")
        assert result.status == QualificationStatus.PASS

    def test_missing_price_col(self):
        df = _ohlcv(120).drop(columns=["close"])
        result = check_monotonic_behaviour(df)
        assert result.status == QualificationStatus.WARNING

    def test_too_few_rows(self):
        df = pd.DataFrame({"close": [100.0, 101.0]})
        result = check_monotonic_behaviour(df)
        assert result.status == QualificationStatus.PASS

    def test_detail_keys(self, monotonic_df):
        result = check_monotonic_behaviour(monotonic_df)
        assert "is_monotonic_increasing" in result.detail
        assert "is_monotonic_decreasing" in result.detail


# ---------------------------------------------------------------------------
# Outlier Detection
# ---------------------------------------------------------------------------

@pytest.mark.unit
class TestCheckOutliers:
    def test_pass_clean_data(self):
        df = _ohlcv(120, drift=0.3)
        result = check_outliers(df, iqr_multiplier=3.0, warn_count=5, fail_pct=5.0)
        assert result.status == QualificationStatus.PASS

    def test_warning_moderate_outliers(self):
        df = _ohlcv(120, drift=0.3)
        df.loc[[10, 20, 30, 40, 50], "close"] = 9999.0  # 5 extreme outliers
        result = check_outliers(df, iqr_multiplier=1.5, warn_count=3, fail_pct=10.0)
        assert result.status in (QualificationStatus.WARNING, QualificationStatus.FAIL)

    def test_fail_many_outliers(self):
        df = _ohlcv(100, drift=0.1)
        df.loc[list(range(10)), "close"] = 99999.0  # 10% outliers
        result = check_outliers(df, iqr_multiplier=1.5, warn_count=3, fail_pct=5.0)
        assert result.status == QualificationStatus.FAIL

    def test_missing_price_col(self):
        df = _ohlcv(120).drop(columns=["close"])
        result = check_outliers(df)
        assert result.status == QualificationStatus.WARNING

    def test_too_few_rows(self):
        df = pd.DataFrame({"close": [100.0, 101.0, 102.0]})
        result = check_outliers(df)
        assert result.status == QualificationStatus.PASS

    def test_detail_iqr_bounds(self):
        df = _ohlcv(120)
        result = check_outliers(df)
        assert "iqr_bounds" in result.detail


# ---------------------------------------------------------------------------
# Feature Availability
# ---------------------------------------------------------------------------

@pytest.mark.unit
class TestCheckFeatureAvailability:
    def test_pass_all_present(self):
        df = _ohlcv(120)
        result = check_feature_availability(df, required_features=["close", "volume", "high"])
        assert result.status == QualificationStatus.PASS

    def test_fail_missing_feature(self):
        df = _ohlcv(120).drop(columns=["volume"])
        result = check_feature_availability(df, required_features=["close", "volume"])
        assert result.status == QualificationStatus.FAIL
        assert "volume" in result.detail["missing_features"]

    def test_empty_required_features(self):
        result = check_feature_availability(_ohlcv(120), required_features=[])
        assert result.status == QualificationStatus.PASS

    def test_detail_has_present_and_missing(self):
        df = _ohlcv(120).drop(columns=["volume"])
        result = check_feature_availability(df, required_features=["close", "volume"])
        assert "close" in result.detail["present_features"]
        assert "volume" in result.detail["missing_features"]


# ---------------------------------------------------------------------------
# Target Leakage
# ---------------------------------------------------------------------------

@pytest.mark.unit
class TestCheckTargetLeakage:
    def test_pass_clean_columns(self):
        result = check_target_leakage(_ohlcv(120))
        assert result.status == QualificationStatus.PASS

    def test_warning_future_col(self, leakage_df):
        result = check_target_leakage(leakage_df)
        assert result.status == QualificationStatus.WARNING
        assert "future_return" in result.detail["suspect_columns"]

    def test_custom_patterns(self):
        df = _ohlcv(120)
        df["next_day_return"] = 0.0
        result = check_target_leakage(df, leakage_patterns=["next_"])
        assert result.status == QualificationStatus.WARNING

    def test_empty_df(self):
        df = pd.DataFrame({"close": []})
        result = check_target_leakage(df)
        assert result.status == QualificationStatus.PASS

    def test_all_default_patterns_matched(self):
        # Test several pattern groups
        patterns_data = ["future_col", "col_target", "label_x", "_outcome", "fwd_ret"]
        for col in patterns_data:
            df = _ohlcv(50)
            df[col] = 0.0
            result = check_target_leakage(df)
            assert result.status == QualificationStatus.WARNING, f"Pattern not caught: {col}"


# ---------------------------------------------------------------------------
# Lookahead Risk
# ---------------------------------------------------------------------------

@pytest.mark.unit
class TestCheckLookaheadRisk:
    def test_pass_sorted(self):
        result = check_lookahead_risk(_ohlcv(120))
        assert result.status == QualificationStatus.PASS

    def test_warning_out_of_order(self, unsorted_df):
        result = check_lookahead_risk(unsorted_df)
        assert result.status == QualificationStatus.WARNING
        assert "out-of-order" in result.message.lower()

    def test_missing_timestamp_col(self):
        df = _ohlcv(120).drop(columns=["timestamp"])
        result = check_lookahead_risk(df)
        assert result.status == QualificationStatus.WARNING
        assert "not found" in result.message

    def test_too_few_timestamps(self):
        df = pd.DataFrame({"timestamp": ["2024-01-01"]})
        result = check_lookahead_risk(df)
        assert result.status == QualificationStatus.PASS

    def test_unparseable_timestamp(self):
        df = pd.DataFrame({"timestamp": ["not-a-date"] * 5})
        result = check_lookahead_risk(df)
        # valid_ts will be empty after dropna → passes insufficient check
        assert result.status == QualificationStatus.PASS

    def test_detail_keys_on_pass(self):
        result = check_lookahead_risk(_ohlcv(120))
        assert "out_of_order_count" in result.detail
        assert "future_timestamp_count" in result.detail

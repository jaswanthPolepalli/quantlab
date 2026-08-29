"""
quantlab_dataset_qualification.checks
======================================
Individual qualification check implementations.

Each check is a pure function that accepts a pandas DataFrame and a
configuration dict, and returns a :class:`CheckResult`.

Checks
------
* check_row_count             – minimum row threshold
* check_missing_values        – fraction of NaN values
* check_duplicate_rows        – exact duplicate rows
* check_date_gaps             – unexpected gaps in the timestamp index
* check_constant_columns      – columns with zero variance
* check_low_variance          – columns whose coefficient of variation is below threshold
* check_price_drift           – cumulative percentage drift of the close price
* check_monotonic_behaviour   – whether close price is strictly monotonic
* check_outliers              – IQR-based outlier detection on close price
* check_feature_availability  – required feature columns are present
* check_target_leakage        – looks for future-leaking column names
* check_lookahead_risk        – looks for sorting anomalies or future timestamps
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from quantlab_dataset_qualification.report import CheckResult
from quantlab_dataset_qualification.status import QualificationStatus

# ---------------------------------------------------------------------------
# Row Count
# ---------------------------------------------------------------------------

_DEFAULT_MIN_ROWS = 50
_DEFAULT_WARN_ROWS = 100


def check_row_count(
    df: pd.DataFrame,
    *,
    min_rows: int = _DEFAULT_MIN_ROWS,
    warn_rows: int = _DEFAULT_WARN_ROWS,
) -> CheckResult:
    """FAIL if rows < min_rows; WARNING if rows < warn_rows."""
    n = len(df)
    if n < min_rows:
        return CheckResult(
            check_name="row_count",
            status=QualificationStatus.FAIL,
            message=f"Dataset too small: {n} rows (minimum {min_rows}).",
            detail={"row_count": n, "min_rows": min_rows},
        )
    if n < warn_rows:
        return CheckResult(
            check_name="row_count",
            status=QualificationStatus.WARNING,
            message=f"Dataset is small: {n} rows. At least {warn_rows} recommended.",
            detail={"row_count": n, "warn_rows": warn_rows},
        )
    return CheckResult(
        check_name="row_count",
        status=QualificationStatus.PASS,
        message=f"Row count adequate: {n} rows.",
        detail={"row_count": n},
    )


# ---------------------------------------------------------------------------
# Missing Values
# ---------------------------------------------------------------------------

_DEFAULT_MISSING_FAIL_PCT = 20.0
_DEFAULT_MISSING_WARN_PCT = 5.0


def check_missing_values(
    df: pd.DataFrame,
    *,
    fail_pct: float = _DEFAULT_MISSING_FAIL_PCT,
    warn_pct: float = _DEFAULT_MISSING_WARN_PCT,
    columns: list[str] | None = None,
) -> CheckResult:
    """FAIL if overall NaN% ≥ fail_pct; WARNING if ≥ warn_pct."""
    subset = df[columns] if columns else df
    total_cells = subset.size
    missing_count = int(subset.isna().sum().sum())
    missing_pct = (missing_count / total_cells * 100) if total_cells else 0.0
    per_col: dict[str, int] = subset.isna().sum().to_dict()

    if missing_pct >= fail_pct:
        return CheckResult(
            check_name="missing_values",
            status=QualificationStatus.FAIL,
            message=f"Excessive missing values: {missing_pct:.2f}% (threshold {fail_pct}%).",
            detail={"missing_pct": round(missing_pct, 4), "per_column": per_col},
        )
    if missing_pct >= warn_pct:
        return CheckResult(
            check_name="missing_values",
            status=QualificationStatus.WARNING,
            message=f"Missing values detected: {missing_pct:.2f}% (warn threshold {warn_pct}%).",
            detail={"missing_pct": round(missing_pct, 4), "per_column": per_col},
        )
    return CheckResult(
        check_name="missing_values",
        status=QualificationStatus.PASS,
        message=f"Missing values within acceptable range: {missing_pct:.2f}%.",
        detail={"missing_pct": round(missing_pct, 4), "per_column": per_col},
    )


# ---------------------------------------------------------------------------
# Duplicate Rows
# ---------------------------------------------------------------------------

_DEFAULT_DUPLICATE_FAIL_PCT = 5.0
_DEFAULT_DUPLICATE_WARN_PCT = 1.0


def check_duplicate_rows(
    df: pd.DataFrame,
    *,
    fail_pct: float = _DEFAULT_DUPLICATE_FAIL_PCT,
    warn_pct: float = _DEFAULT_DUPLICATE_WARN_PCT,
    subset: list[str] | None = None,
) -> CheckResult:
    """FAIL if duplicate rows ≥ fail_pct; WARNING if ≥ warn_pct."""
    dup_count = int(df.duplicated(subset=subset).sum())
    total = len(df)
    dup_pct = (dup_count / total * 100) if total else 0.0

    if dup_pct >= fail_pct:
        return CheckResult(
            check_name="duplicate_rows",
            status=QualificationStatus.FAIL,
            message=f"Too many duplicate rows: {dup_count} ({dup_pct:.2f}%).",
            detail={"duplicate_count": dup_count, "duplicate_pct": round(dup_pct, 4)},
        )
    if dup_pct >= warn_pct:
        return CheckResult(
            check_name="duplicate_rows",
            status=QualificationStatus.WARNING,
            message=f"Duplicate rows detected: {dup_count} ({dup_pct:.2f}%).",
            detail={"duplicate_count": dup_count, "duplicate_pct": round(dup_pct, 4)},
        )
    return CheckResult(
        check_name="duplicate_rows",
        status=QualificationStatus.PASS,
        message=f"No significant duplicate rows: {dup_count}.",
        detail={"duplicate_count": dup_count, "duplicate_pct": round(dup_pct, 4)},
    )


# ---------------------------------------------------------------------------
# Date Gaps
# ---------------------------------------------------------------------------

_DEFAULT_MAX_GAP_DAYS = 7
_DEFAULT_GAP_WARN_COUNT = 5


def check_date_gaps(
    df: pd.DataFrame,
    *,
    timestamp_col: str = "timestamp",
    max_gap_days: int = _DEFAULT_MAX_GAP_DAYS,
    warn_count: int = _DEFAULT_GAP_WARN_COUNT,
) -> CheckResult:
    """WARNING if date gaps exceed max_gap_days; FAIL if > 3× warn_count gaps."""
    if timestamp_col not in df.columns:
        return CheckResult(
            check_name="date_gaps",
            status=QualificationStatus.WARNING,
            message=f"Timestamp column '{timestamp_col}' not found; date gap check skipped.",
            detail={"timestamp_col": timestamp_col},
        )
    try:
        ts = pd.to_datetime(df[timestamp_col], errors="coerce").dropna().sort_values()
    except Exception as exc:
        return CheckResult(
            check_name="date_gaps",
            status=QualificationStatus.WARNING,
            message=f"Could not parse timestamp column: {exc}",
            detail={},
        )

    if len(ts) < 2:
        return CheckResult(
            check_name="date_gaps",
            status=QualificationStatus.PASS,
            message="Insufficient timestamps to detect gaps.",
            detail={"gap_count": 0},
        )

    diffs = ts.diff().dropna()
    large_gaps = diffs[diffs > pd.Timedelta(days=max_gap_days)]
    gap_count = len(large_gaps)
    largest_gap_days = float(large_gaps.max().days) if gap_count else 0.0

    if gap_count > warn_count * 3:
        return CheckResult(
            check_name="date_gaps",
            status=QualificationStatus.FAIL,
            message=(
                f"Excessive date gaps: {gap_count} gaps > {max_gap_days} days. "
                "Increase date range or source a complete dataset."
            ),
            detail={"gap_count": gap_count, "largest_gap_days": largest_gap_days},
        )
    if gap_count > warn_count:
        return CheckResult(
            check_name="date_gaps",
            status=QualificationStatus.WARNING,
            message=f"Date gaps detected: {gap_count} gap(s) exceeding {max_gap_days} days.",
            detail={"gap_count": gap_count, "largest_gap_days": largest_gap_days},
        )
    return CheckResult(
        check_name="date_gaps",
        status=QualificationStatus.PASS,
        message=f"Date continuity acceptable: {gap_count} gap(s) > {max_gap_days} days.",
        detail={"gap_count": gap_count, "largest_gap_days": largest_gap_days},
    )


# ---------------------------------------------------------------------------
# Constant Columns
# ---------------------------------------------------------------------------


def check_constant_columns(
    df: pd.DataFrame,
    *,
    columns: list[str] | None = None,
) -> CheckResult:
    """WARNING for each column whose unique value count == 1."""
    numeric_cols = columns or list(df.select_dtypes(include="number").columns)
    constant = [c for c in numeric_cols if df[c].nunique() <= 1]
    if constant:
        return CheckResult(
            check_name="constant_columns",
            status=QualificationStatus.WARNING,
            message=f"Constant column(s) detected: {constant}. No volatility.",
            detail={"constant_columns": constant},
        )
    return CheckResult(
        check_name="constant_columns",
        status=QualificationStatus.PASS,
        message="No constant columns detected.",
        detail={"constant_columns": []},
    )


# ---------------------------------------------------------------------------
# Low Variance
# ---------------------------------------------------------------------------

_DEFAULT_LOW_CV_THRESHOLD = 0.01  # coefficient of variation < 1%


def check_low_variance(
    df: pd.DataFrame,
    *,
    columns: list[str] | None = None,
    cv_threshold: float = _DEFAULT_LOW_CV_THRESHOLD,
) -> CheckResult:
    """WARNING for numeric columns whose CV < cv_threshold."""
    numeric_cols = columns or list(df.select_dtypes(include="number").columns)
    low_var: list[str] = []
    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) == 0:
            continue
        mean = series.mean()
        if mean == 0:
            continue
        cv = series.std() / abs(mean)
        if cv < cv_threshold:
            low_var.append(col)

    if low_var:
        return CheckResult(
            check_name="low_variance",
            status=QualificationStatus.WARNING,
            message=f"Low-variance column(s): {low_var} (CV < {cv_threshold}).",
            detail={"low_variance_columns": low_var, "cv_threshold": cv_threshold},
        )
    return CheckResult(
        check_name="low_variance",
        status=QualificationStatus.PASS,
        message="All numeric columns have sufficient variance.",
        detail={"low_variance_columns": [], "cv_threshold": cv_threshold},
    )


# ---------------------------------------------------------------------------
# Price Drift
# ---------------------------------------------------------------------------

_DEFAULT_DRIFT_WARN_PCT = 80.0
_DEFAULT_DRIFT_FAIL_PCT = 200.0


def check_price_drift(
    df: pd.DataFrame,
    *,
    price_col: str = "close",
    warn_pct: float = _DEFAULT_DRIFT_WARN_PCT,
    fail_pct: float = _DEFAULT_DRIFT_FAIL_PCT,
) -> CheckResult:
    """WARNING / FAIL when cumulative close price drift is extreme."""
    if price_col not in df.columns:
        return CheckResult(
            check_name="price_drift",
            status=QualificationStatus.WARNING,
            message=f"Price column '{price_col}' not found; drift check skipped.",
            detail={},
        )
    series = pd.to_numeric(df[price_col], errors="coerce").dropna()
    if len(series) < 2:
        return CheckResult(
            check_name="price_drift",
            status=QualificationStatus.PASS,
            message="Insufficient data for price drift check.",
            detail={"drift_pct": None},
        )
    first_price = float(series.iloc[0])
    last_price = float(series.iloc[-1])
    if first_price == 0:
        return CheckResult(
            check_name="price_drift",
            status=QualificationStatus.WARNING,
            message="First close price is zero; drift percentage is undefined.",
            detail={"drift_pct": None},
        )
    drift_pct = abs((last_price - first_price) / first_price * 100)

    if drift_pct >= fail_pct:
        return CheckResult(
            check_name="price_drift",
            status=QualificationStatus.FAIL,
            message=(
                f"Extreme price drift: {drift_pct:.2f}% (threshold {fail_pct}%). "
                "Include bearish regime or normalise prices."
            ),
            detail={"drift_pct": round(drift_pct, 4), "first": first_price, "last": last_price},
        )
    if drift_pct >= warn_pct:
        return CheckResult(
            check_name="price_drift",
            status=QualificationStatus.WARNING,
            message=(
                f"High price drift: {drift_pct:.2f}%. "
                "Consider including bearish regime and sideways market data."
            ),
            detail={"drift_pct": round(drift_pct, 4), "first": first_price, "last": last_price},
        )
    return CheckResult(
        check_name="price_drift",
        status=QualificationStatus.PASS,
        message=f"Price drift within acceptable range: {drift_pct:.2f}%.",
        detail={"drift_pct": round(drift_pct, 4), "first": first_price, "last": last_price},
    )


# ---------------------------------------------------------------------------
# Monotonic Behaviour
# ---------------------------------------------------------------------------


def check_monotonic_behaviour(
    df: pd.DataFrame,
    *,
    price_col: str = "close",
) -> CheckResult:
    """WARNING when close price is strictly monotonically increasing or decreasing."""
    if price_col not in df.columns:
        return CheckResult(
            check_name="monotonic_behaviour",
            status=QualificationStatus.WARNING,
            message=f"Price column '{price_col}' not found; monotonic check skipped.",
            detail={},
        )
    series = pd.to_numeric(df[price_col], errors="coerce").dropna()
    if len(series) < 3:
        return CheckResult(
            check_name="monotonic_behaviour",
            status=QualificationStatus.PASS,
            message="Insufficient data for monotonic check.",
            detail={"is_monotonic_increasing": None, "is_monotonic_decreasing": None},
        )

    is_inc = bool(series.is_monotonic_increasing)
    is_dec = bool(series.is_monotonic_decreasing)

    if is_inc or is_dec:
        direction = "increasing" if is_inc else "decreasing"
        return CheckResult(
            check_name="monotonic_behaviour",
            status=QualificationStatus.WARNING,
            message=(
                f"Dataset is monotonic ({direction} close price). "
                "Monotonic trend detected. "
                "Add sideways market and bearish regime data."
            ),
            detail={"is_monotonic_increasing": is_inc, "is_monotonic_decreasing": is_dec},
        )
    return CheckResult(
        check_name="monotonic_behaviour",
        status=QualificationStatus.PASS,
        message="Close price is not strictly monotonic.",
        detail={"is_monotonic_increasing": is_inc, "is_monotonic_decreasing": is_dec},
    )


# ---------------------------------------------------------------------------
# Outlier Detection
# ---------------------------------------------------------------------------

_DEFAULT_OUTLIER_IQR_MULTIPLIER = 3.0
_DEFAULT_OUTLIER_WARN_COUNT = 5
_DEFAULT_OUTLIER_FAIL_PCT = 5.0


def check_outliers(
    df: pd.DataFrame,
    *,
    price_col: str = "close",
    iqr_multiplier: float = _DEFAULT_OUTLIER_IQR_MULTIPLIER,
    warn_count: int = _DEFAULT_OUTLIER_WARN_COUNT,
    fail_pct: float = _DEFAULT_OUTLIER_FAIL_PCT,
) -> CheckResult:
    """IQR-based outlier detection on the close price column."""
    if price_col not in df.columns:
        return CheckResult(
            check_name="outliers",
            status=QualificationStatus.WARNING,
            message=f"Price column '{price_col}' not found; outlier check skipped.",
            detail={},
        )
    series = pd.to_numeric(df[price_col], errors="coerce").dropna()
    if len(series) < 4:
        return CheckResult(
            check_name="outliers",
            status=QualificationStatus.PASS,
            message="Insufficient data for outlier detection.",
            detail={"outlier_count": 0},
        )

    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))
    iqr = q3 - q1
    lower = q1 - iqr_multiplier * iqr
    upper = q3 + iqr_multiplier * iqr
    outlier_count = int(((series < lower) | (series > upper)).sum())
    outlier_pct = outlier_count / len(series) * 100

    if outlier_pct >= fail_pct:
        return CheckResult(
            check_name="outliers",
            status=QualificationStatus.FAIL,
            message=(
                f"Excessive outliers: {outlier_count} ({outlier_pct:.2f}%) in '{price_col}'. "
                "Inspect and clean the dataset."
            ),
            detail={
                "outlier_count": outlier_count,
                "outlier_pct": round(outlier_pct, 4),
                "iqr_bounds": [round(lower, 4), round(upper, 4)],
            },
        )
    if outlier_count >= warn_count:
        return CheckResult(
            check_name="outliers",
            status=QualificationStatus.WARNING,
            message=f"Outliers detected: {outlier_count} in '{price_col}'.",
            detail={
                "outlier_count": outlier_count,
                "outlier_pct": round(outlier_pct, 4),
                "iqr_bounds": [round(lower, 4), round(upper, 4)],
            },
        )
    return CheckResult(
        check_name="outliers",
        status=QualificationStatus.PASS,
        message=f"Outlier count within acceptable range: {outlier_count}.",
        detail={
            "outlier_count": outlier_count,
            "outlier_pct": round(outlier_pct, 4),
            "iqr_bounds": [round(lower, 4), round(upper, 4)],
        },
    )


# ---------------------------------------------------------------------------
# Feature Availability
# ---------------------------------------------------------------------------


def check_feature_availability(
    df: pd.DataFrame,
    *,
    required_features: list[str],
) -> CheckResult:
    """FAIL if any required feature columns are absent."""
    if not required_features:
        return CheckResult(
            check_name="feature_availability",
            status=QualificationStatus.PASS,
            message="No required features specified.",
            detail={"missing_features": []},
        )
    missing = [f for f in required_features if f not in df.columns]
    present = [f for f in required_features if f in df.columns]
    if missing:
        return CheckResult(
            check_name="feature_availability",
            status=QualificationStatus.FAIL,
            message=(
                f"Missing required feature column(s): {missing}. "
                "Insufficient feature diversity."
            ),
            detail={"missing_features": missing, "present_features": present},
        )
    return CheckResult(
        check_name="feature_availability",
        status=QualificationStatus.PASS,
        message=f"All {len(required_features)} required feature(s) present.",
        detail={"present_features": present, "missing_features": []},
    )


# ---------------------------------------------------------------------------
# Target Leakage Indicators
# ---------------------------------------------------------------------------

_LEAKAGE_PATTERNS: list[str] = [
    "future_",
    "_future",
    "target_",
    "_target",
    "label_",
    "_label",
    "outcome_",
    "_outcome",
    "leak_",
    "_leak",
    "next_",
    "fwd_",
    "_fwd",
]


def check_target_leakage(
    df: pd.DataFrame,
    *,
    leakage_patterns: list[str] | None = None,
) -> CheckResult:
    """WARNING if column names match known target-leakage patterns."""
    patterns = leakage_patterns if leakage_patterns is not None else _LEAKAGE_PATTERNS
    suspect: list[str] = []
    for col in df.columns:
        col_lower = col.lower()
        for pattern in patterns:
            if pattern in col_lower:
                suspect.append(col)
                break

    if suspect:
        return CheckResult(
            check_name="target_leakage",
            status=QualificationStatus.WARNING,
            message=(
                f"Potential target leakage indicators detected in column(s): {suspect}. "
                "Review for future-looking information."
            ),
            detail={"suspect_columns": suspect},
        )
    return CheckResult(
        check_name="target_leakage",
        status=QualificationStatus.PASS,
        message="No target leakage indicators detected in column names.",
        detail={"suspect_columns": []},
    )


# ---------------------------------------------------------------------------
# Lookahead Risk Indicators
# ---------------------------------------------------------------------------


def check_lookahead_risk(
    df: pd.DataFrame,
    *,
    timestamp_col: str = "timestamp",
) -> CheckResult:
    """WARNING if the timestamp column is not monotonically increasing (potential sorting issue)."""
    if timestamp_col not in df.columns:
        return CheckResult(
            check_name="lookahead_risk",
            status=QualificationStatus.WARNING,
            message=f"Timestamp column '{timestamp_col}' not found; lookahead check skipped.",
            detail={},
        )
    try:
        ts = pd.to_datetime(df[timestamp_col], errors="coerce")
    except Exception as exc:
        return CheckResult(
            check_name="lookahead_risk",
            status=QualificationStatus.WARNING,
            message=f"Could not parse timestamp for lookahead check: {exc}",
            detail={},
        )

    valid_ts = ts.dropna()
    if len(valid_ts) < 2:
        return CheckResult(
            check_name="lookahead_risk",
            status=QualificationStatus.PASS,
            message="Insufficient timestamps to assess lookahead risk.",
            detail={},
        )

    if not valid_ts.is_monotonic_increasing:
        out_of_order = int((valid_ts.diff().dropna() < pd.Timedelta(0)).sum())
        return CheckResult(
            check_name="lookahead_risk",
            status=QualificationStatus.WARNING,
            message=(
                f"Timestamps are not monotonically increasing: {out_of_order} out-of-order row(s). "
                "This is a lookahead risk indicator. Sort the dataset by timestamp before use."
            ),
            detail={"out_of_order_count": out_of_order},
        )

    # Future timestamp check – any timestamp after today
    now = pd.Timestamp.now(tz=None)
    if valid_ts.dt.tz is not None:
        now = pd.Timestamp.now(tz="UTC")
    future_ts = int((valid_ts > now).sum())
    if future_ts:
        return CheckResult(
            check_name="lookahead_risk",
            status=QualificationStatus.WARNING,
            message=(
                f"{future_ts} future timestamp(s) detected. "
                "Dataset may contain forward-looking data."
            ),
            detail={"future_timestamp_count": future_ts},
        )

    return CheckResult(
        check_name="lookahead_risk",
        status=QualificationStatus.PASS,
        message="Timestamps are monotonically increasing with no future values.",
        detail={"out_of_order_count": 0, "future_timestamp_count": 0},
    )


# ---------------------------------------------------------------------------
# Dispatch table  (used by the qualifier)
# ---------------------------------------------------------------------------

CHECK_REGISTRY: dict[str, Any] = {
    "row_count": check_row_count,
    "missing_values": check_missing_values,
    "duplicate_rows": check_duplicate_rows,
    "date_gaps": check_date_gaps,
    "constant_columns": check_constant_columns,
    "low_variance": check_low_variance,
    "price_drift": check_price_drift,
    "monotonic_behaviour": check_monotonic_behaviour,
    "outliers": check_outliers,
    "feature_availability": check_feature_availability,
    "target_leakage": check_target_leakage,
    "lookahead_risk": check_lookahead_risk,
}

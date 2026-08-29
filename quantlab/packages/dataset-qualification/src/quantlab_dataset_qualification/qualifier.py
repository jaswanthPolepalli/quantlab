"""
quantlab_dataset_qualification.qualifier
=========================================
DatasetQualifier – the primary entry point for the Dataset Qualification
Framework.

Usage
-----
::

    from kernel.events import EventDispatcher
    from quantlab_dataset_qualification import DatasetQualifier, QualificationConfig

    config = QualificationConfig(min_rows=50, required_features=["close", "volume"])
    qualifier = DatasetQualifier(dispatcher=dispatcher, config=config)
    report = qualifier.qualify(dataframe, dataset_id="my-dataset")

The qualifier:
    1. Runs all configured checks.
    2. Computes dataset statistics.
    3. Derives the suitability score (0–100).
    4. Assembles the :class:`~quantlab_dataset_qualification.report.QualificationReport`.
    5. Persists the report to the evidence directory (if configured).
    6. Publishes ``dataset.qualified`` or ``dataset.rejected`` via the kernel dispatcher.
    7. Logs all operations through the kernel logger.

Events
------
* ``dataset.qualified`` – published when overall_status is PASS or WARNING
* ``dataset.rejected``  – published when overall_status is FAIL

Logging
-------
Uses ``kernel.logging.get_logger``.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

import pandas as pd

from kernel.events import Event, EventDispatcher
from kernel.logging import get_logger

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
from quantlab_dataset_qualification.report import (
    CheckResult,
    DatasetStatistics,
    QualificationReport,
)
from quantlab_dataset_qualification.status import QualificationStatus

_LOG = get_logger("quantlab.dataset_qualification.qualifier")

# Event types
EVENT_QUALIFIED = "dataset.qualified"
EVENT_REJECTED = "dataset.rejected"

# Score weights per check (must sum to 100)
_CHECK_WEIGHTS: dict[str, float] = {
    "row_count": 12.0,
    "missing_values": 12.0,
    "duplicate_rows": 8.0,
    "date_gaps": 8.0,
    "constant_columns": 8.0,
    "low_variance": 8.0,
    "price_drift": 8.0,
    "monotonic_behaviour": 10.0,
    "outliers": 8.0,
    "feature_availability": 8.0,
    "target_leakage": 5.0,
    "lookahead_risk": 5.0,
}


@dataclass
class QualificationConfig:
    """Configuration for the qualification run.

    Parameters
    ----------
    min_rows:
        Absolute minimum rows required (FAIL below this).
    warn_rows:
        Rows threshold that triggers a WARNING.
    missing_fail_pct:
        Overall NaN percentage that triggers a FAIL.
    missing_warn_pct:
        Overall NaN percentage that triggers a WARNING.
    duplicate_fail_pct:
        Duplicate row percentage that triggers a FAIL.
    duplicate_warn_pct:
        Duplicate row percentage that triggers a WARNING.
    max_gap_days:
        Maximum acceptable date gap in calendar days.
    price_col:
        Column name used as the primary price series for drift/monotonic/outlier checks.
    timestamp_col:
        Column name used as the timestamp for date gap / lookahead checks.
    required_features:
        List of column names that must be present for the experiment.
    drift_warn_pct:
        Cumulative price drift % that triggers a WARNING.
    drift_fail_pct:
        Cumulative price drift % that triggers a FAIL.
    outlier_iqr_multiplier:
        IQR multiplier for outlier detection fence.
    evidence_dir:
        If set, the qualification report JSON will be persisted here.
    enabled_checks:
        Subset of check names to run. If None, all checks are run.
    """

    min_rows: int = 50
    warn_rows: int = 100
    missing_fail_pct: float = 20.0
    missing_warn_pct: float = 5.0
    duplicate_fail_pct: float = 5.0
    duplicate_warn_pct: float = 1.0
    max_gap_days: int = 7
    price_col: str = "close"
    timestamp_col: str = "timestamp"
    required_features: list[str] = field(default_factory=lambda: ["open", "high", "low", "close", "volume"])
    drift_warn_pct: float = 80.0
    drift_fail_pct: float = 200.0
    outlier_iqr_multiplier: float = 3.0
    evidence_dir: str | None = None
    enabled_checks: list[str] | None = None


class DatasetQualifier:
    """Evaluates whether a dataset is scientifically suitable for experimentation.

    Parameters
    ----------
    dispatcher:
        Kernel event dispatcher for lifecycle event publishing.
        If ``None``, events are silently suppressed.
    config:
        :class:`QualificationConfig` instance. Defaults to standard thresholds.
    """

    def __init__(
        self,
        dispatcher: EventDispatcher | None = None,
        *,
        config: QualificationConfig | None = None,
    ) -> None:
        self._dispatcher = dispatcher
        self._config = config or QualificationConfig()
        _LOG.info(
            "DatasetQualifier initialised",
            extra={"evidence_dir": self._config.evidence_dir},
        )

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def qualify(
        self,
        df: pd.DataFrame,
        *,
        dataset_id: str = "unknown",
    ) -> QualificationReport:
        """Qualify *df* and return a :class:`QualificationReport`.

        Parameters
        ----------
        df:
            The pandas DataFrame to qualify.
        dataset_id:
            Caller-supplied identifier for the dataset (used in the report
            and event payloads).

        Returns
        -------
        QualificationReport
            Complete qualification report with status, score, and check details.
        """
        _LOG.info("DatasetQualifier: starting qualification for dataset_id='%s'", dataset_id)
        cfg = self._config

        # ── Run all checks ────────────────────────────────────────────
        check_results: list[CheckResult] = self._run_checks(df, cfg)

        # ── Compute statistics ─────────────────────────────────────────
        stats = self._compute_statistics(df, check_results, cfg)

        # ── Derive overall status & score ──────────────────────────────
        overall_status, suitability_score = self._derive_status_and_score(check_results)

        # ── Collect warnings, failures, recommendations ────────────────
        warnings, failures, recommendations = self._collect_messages(
            check_results, overall_status, stats
        )

        # ── Build report ───────────────────────────────────────────────
        report = QualificationReport(
            dataset_id=dataset_id,
            qualified_at=datetime.now(tz=UTC),
            overall_status=overall_status,
            suitability_score=round(suitability_score, 2),
            warnings=tuple(warnings),
            failures=tuple(failures),
            recommendations=tuple(recommendations),
            dataset_statistics=stats,
            check_results=tuple(check_results),
        )

        _LOG.info(
            "DatasetQualifier: qualification complete",
            extra={
                "dataset_id": dataset_id,
                "status": overall_status.value,
                "score": report.suitability_score,
                "warnings": len(warnings),
                "failures": len(failures),
            },
        )

        # ── Persist ────────────────────────────────────────────────────
        if cfg.evidence_dir:
            self._persist(report, cfg.evidence_dir)

        # ── Publish event ──────────────────────────────────────────────
        self._publish(report)

        return report

    # ------------------------------------------------------------------
    # Check execution
    # ------------------------------------------------------------------

    def _run_checks(self, df: pd.DataFrame, cfg: QualificationConfig) -> list[CheckResult]:
        """Execute each enabled check and return the results."""
        enabled = set(cfg.enabled_checks) if cfg.enabled_checks else None

        def _skip(name: str) -> bool:
            return enabled is not None and name not in enabled

        results: list[CheckResult] = []

        if not _skip("row_count"):
            results.append(
                check_row_count(df, min_rows=cfg.min_rows, warn_rows=cfg.warn_rows)
            )
        if not _skip("missing_values"):
            results.append(
                check_missing_values(
                    df,
                    fail_pct=cfg.missing_fail_pct,
                    warn_pct=cfg.missing_warn_pct,
                )
            )
        if not _skip("duplicate_rows"):
            results.append(
                check_duplicate_rows(
                    df,
                    fail_pct=cfg.duplicate_fail_pct,
                    warn_pct=cfg.duplicate_warn_pct,
                )
            )
        if not _skip("date_gaps"):
            results.append(
                check_date_gaps(df, timestamp_col=cfg.timestamp_col, max_gap_days=cfg.max_gap_days)
            )
        if not _skip("constant_columns"):
            results.append(check_constant_columns(df))
        if not _skip("low_variance"):
            results.append(check_low_variance(df))
        if not _skip("price_drift"):
            results.append(
                check_price_drift(
                    df,
                    price_col=cfg.price_col,
                    warn_pct=cfg.drift_warn_pct,
                    fail_pct=cfg.drift_fail_pct,
                )
            )
        if not _skip("monotonic_behaviour"):
            results.append(check_monotonic_behaviour(df, price_col=cfg.price_col))
        if not _skip("outliers"):
            results.append(
                check_outliers(
                    df,
                    price_col=cfg.price_col,
                    iqr_multiplier=cfg.outlier_iqr_multiplier,
                )
            )
        if not _skip("feature_availability"):
            results.append(
                check_feature_availability(df, required_features=cfg.required_features)
            )
        if not _skip("target_leakage"):
            results.append(check_target_leakage(df))
        if not _skip("lookahead_risk"):
            results.append(check_lookahead_risk(df, timestamp_col=cfg.timestamp_col))

        return results

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------

    def _compute_statistics(
        self,
        df: pd.DataFrame,
        check_results: list[CheckResult],
        cfg: QualificationConfig,
    ) -> DatasetStatistics:
        """Derive scalar dataset statistics from the DataFrame and check results."""
        row_count = len(df)
        col_count = len(df.columns)
        missing_count = int(df.isna().sum().sum())
        total_cells = df.size
        missing_pct = round(missing_count / total_cells * 100, 4) if total_cells else 0.0
        dup_count = int(df.duplicated().sum())

        # Date range
        ts_start: str | None = None
        ts_end: str | None = None
        if cfg.timestamp_col in df.columns:
            try:
                ts = pd.to_datetime(df[cfg.timestamp_col], errors="coerce").dropna()
                if len(ts):
                    ts_start = ts.min().isoformat()
                    ts_end = ts.max().isoformat()
            except Exception:
                pass

        # Date gaps – find from check_results
        gap_count = 0
        for cr in check_results:
            if cr.check_name == "date_gaps":
                gap_count = int(cr.detail.get("gap_count", 0))

        # Constant / low-variance columns
        const_count = 0
        for cr in check_results:
            if cr.check_name == "constant_columns":
                const_count = len(cr.detail.get("constant_columns", []))

        low_var_count = 0
        for cr in check_results:
            if cr.check_name == "low_variance":
                low_var_count = len(cr.detail.get("low_variance_columns", []))

        # Price drift
        drift_pct: float | None = None
        for cr in check_results:
            if cr.check_name == "price_drift":
                drift_pct = cr.detail.get("drift_pct")

        # Monotonic
        is_mono_inc: bool | None = None
        is_mono_dec: bool | None = None
        for cr in check_results:
            if cr.check_name == "monotonic_behaviour":
                is_mono_inc = cr.detail.get("is_monotonic_increasing")
                is_mono_dec = cr.detail.get("is_monotonic_decreasing")

        # Outliers
        outlier_count = 0
        for cr in check_results:
            if cr.check_name == "outliers":
                outlier_count = int(cr.detail.get("outlier_count", 0))

        # Feature count (columns that are numeric, excluding price_col and timestamp_col)
        numeric_cols = list(df.select_dtypes(include="number").columns)
        feature_col_count = len(numeric_cols)

        return DatasetStatistics(
            row_count=row_count,
            column_count=col_count,
            missing_value_count=missing_count,
            missing_value_pct=missing_pct,
            duplicate_row_count=dup_count,
            date_range_start=ts_start,
            date_range_end=ts_end,
            date_gap_count=gap_count,
            constant_column_count=const_count,
            low_variance_column_count=low_var_count,
            price_drift_pct=drift_pct,
            is_monotonic_increasing=is_mono_inc,
            is_monotonic_decreasing=is_mono_dec,
            outlier_count=outlier_count,
            feature_column_count=feature_col_count,
        )

    # ------------------------------------------------------------------
    # Status & score derivation
    # ------------------------------------------------------------------

    def _derive_status_and_score(
        self, check_results: list[CheckResult]
    ) -> tuple[QualificationStatus, float]:
        """Compute overall status and suitability score from check results.

        Scoring
        -------
        * PASS  check  → full weight for that check
        * WARNING check → half weight
        * FAIL check   → zero weight; overall status = FAIL
        """
        has_fail = False
        has_warning = False
        score = 0.0
        accounted_weight = 0.0

        for cr in check_results:
            weight = _CHECK_WEIGHTS.get(cr.check_name, 0.0)
            accounted_weight += weight
            if cr.status == QualificationStatus.FAIL:
                has_fail = True
            elif cr.status == QualificationStatus.WARNING:
                has_warning = True
                score += weight * 0.5
            else:
                score += weight

        # Normalise score to the actually-run weight total (in case some
        # checks were disabled and their weights are missing).
        if accounted_weight > 0:
            score = score / accounted_weight * 100.0
        else:
            score = 0.0

        if has_fail:
            overall = QualificationStatus.FAIL
        elif has_warning:
            overall = QualificationStatus.WARNING
        else:
            overall = QualificationStatus.PASS

        return overall, round(score, 2)

    # ------------------------------------------------------------------
    # Messaging
    # ------------------------------------------------------------------

    def _collect_messages(
        self,
        check_results: list[CheckResult],
        overall_status: QualificationStatus,
        stats: DatasetStatistics,
    ) -> tuple[list[str], list[str], list[str]]:
        """Derive warnings, failures, and recommendations."""
        warnings: list[str] = []
        failures: list[str] = []
        recommendations: list[str] = []

        for cr in check_results:
            if cr.status == QualificationStatus.WARNING:
                warnings.append(cr.message)
            elif cr.status == QualificationStatus.FAIL:
                failures.append(cr.message)

        # Recommendations
        if stats.row_count < 100:
            recommendations.append("Increase date range to obtain more rows.")
        if stats.is_monotonic_increasing or stats.is_monotonic_decreasing:
            recommendations.append("Dataset is monotonic. Include bearish regime.")
            recommendations.append("Add sideways market data.")
        if stats.price_drift_pct is not None and stats.price_drift_pct >= 80.0:
            recommendations.append("Include bearish regime to reduce price drift bias.")
        if stats.constant_column_count > 0:
            recommendations.append("Remove or replace constant columns. No volatility.")
        if stats.low_variance_column_count > 0:
            recommendations.append("Investigate low-variance columns for data quality issues.")
        if stats.missing_value_count > 0:
            recommendations.append("Address missing values before experiment execution.")
        if stats.duplicate_row_count > 0:
            recommendations.append("Deduplicate rows to avoid experiment bias.")
        if stats.date_gap_count > 5:
            recommendations.append("Investigate date gaps; consider filling or excluding gaps.")
        if stats.feature_column_count < 3:
            recommendations.append("Insufficient feature diversity. Add additional feature columns.")
        if overall_status == QualificationStatus.FAIL:
            recommendations.append("Do not execute experiments on this dataset until issues are resolved.")

        return warnings, failures, list(dict.fromkeys(recommendations))  # preserve order, dedupe

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _persist(self, report: QualificationReport, evidence_dir: str) -> None:
        """Write the qualification report JSON to *evidence_dir*."""
        try:
            os.makedirs(evidence_dir, exist_ok=True)
            filename = f"qualification_{report.report_id}.json"
            path = os.path.join(evidence_dir, filename)
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(report.to_dict(), fh, ensure_ascii=False, indent=2)
            os.replace(tmp, path)
            _LOG.info(
                "DatasetQualifier: report persisted",
                extra={"path": path, "report_id": report.report_id},
            )
        except Exception as exc:  # noqa: BLE001
            _LOG.warning(
                "DatasetQualifier: failed to persist report",
                extra={"error": str(exc)},
            )

    # ------------------------------------------------------------------
    # Event publishing
    # ------------------------------------------------------------------

    def _publish(self, report: QualificationReport) -> None:
        """Publish dataset lifecycle event."""
        if self._dispatcher is None:
            return
        event_type = (
            EVENT_REJECTED
            if report.overall_status == QualificationStatus.FAIL
            else EVENT_QUALIFIED
        )
        payload: dict[str, Any] = {
            "report_id": report.report_id,
            "dataset_id": report.dataset_id,
            "overall_status": report.overall_status.value,
            "suitability_score": report.suitability_score,
            "warning_count": len(report.warnings),
            "failure_count": len(report.failures),
        }
        try:
            event = Event(
                event_type=event_type,
                source="quantlab.dataset_qualification.qualifier",
                payload=payload,
            )
            self._dispatcher.publish(event)
            _LOG.debug("DatasetQualifier: published event '%s'", event_type)
        except Exception as exc:  # noqa: BLE001
            _LOG.warning(
                "DatasetQualifier: failed to publish event",
                extra={"event_type": event_type, "error": str(exc)},
            )

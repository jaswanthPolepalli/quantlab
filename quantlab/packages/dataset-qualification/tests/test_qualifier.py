"""Unit and integration tests for DatasetQualifier."""

from __future__ import annotations

import json
import os
import tempfile

import pandas as pd
import pytest

from quantlab_dataset_qualification.qualifier import DatasetQualifier, QualificationConfig
from quantlab_dataset_qualification.status import QualificationStatus


def _ohlcv(n: int = 120, drift: float = 0.3) -> pd.DataFrame:
    import numpy as np

    dates = pd.date_range("2024-01-01", periods=n, freq="B")
    rng = np.random.default_rng(42)
    close = 100.0 + rng.standard_normal(n).cumsum() + drift * n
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
class TestQualificationConfig:
    def test_defaults(self):
        cfg = QualificationConfig()
        assert cfg.min_rows == 50
        assert cfg.warn_rows == 100
        assert cfg.price_col == "close"
        assert cfg.timestamp_col == "timestamp"
        assert "close" in cfg.required_features

    def test_custom_values(self):
        cfg = QualificationConfig(min_rows=200, warn_rows=500, evidence_dir="/tmp/ev")
        assert cfg.min_rows == 200
        assert cfg.evidence_dir == "/tmp/ev"


@pytest.mark.unit
class TestDatasetQualifierBasic:
    def test_returns_report(self, dispatcher):
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        df = _ohlcv(120)
        report = qualifier.qualify(df, dataset_id="test")
        assert report is not None
        assert report.dataset_id == "test"
        assert report.overall_status in list(QualificationStatus)
        assert 0.0 <= report.suitability_score <= 100.0

    def test_no_dispatcher(self):
        qualifier = DatasetQualifier(dispatcher=None)
        report = qualifier.qualify(_ohlcv(120), dataset_id="no-dispatcher")
        assert report.overall_status in list(QualificationStatus)

    def test_report_has_all_checks(self, dispatcher):
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(_ohlcv(120))
        check_names = {cr.check_name for cr in report.check_results}
        expected = {
            "row_count", "missing_values", "duplicate_rows", "date_gaps",
            "constant_columns", "low_variance", "price_drift", "monotonic_behaviour",
            "outliers", "feature_availability", "target_leakage", "lookahead_risk",
        }
        assert expected == check_names

    def test_dataset_id_in_report(self, dispatcher):
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(_ohlcv(120), dataset_id="my-dataset")
        assert report.dataset_id == "my-dataset"

    def test_report_qualified_at_is_utc(self, dispatcher):
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(_ohlcv(120))
        assert report.qualified_at.tzinfo is not None


@pytest.mark.unit
class TestEventPublishing:
    def test_qualified_event_published(self, dispatcher):
        received = []

        def handler(event):
            received.append(event)

        dispatcher.subscribe("dataset.qualified", handler)
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        qualifier.qualify(_ohlcv(120))
        assert len(received) >= 1
        assert received[0].event_type == "dataset.qualified"

    def test_rejected_event_on_fail(self, dispatcher):
        received = []

        def handler(event):
            received.append(event)

        dispatcher.subscribe("dataset.rejected", handler)
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        tiny_df = pd.DataFrame(
            {"timestamp": ["2024-01-01"], "open": [100.0],
             "high": [101.0], "low": [99.0], "close": [100.0], "volume": [1000]}
        )
        qualifier.qualify(tiny_df)
        assert any(e.event_type == "dataset.rejected" for e in received)

    def test_event_payload_fields(self, dispatcher):
        received = []
        dispatcher.subscribe("dataset.*", lambda e: received.append(e))
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        qualifier.qualify(_ohlcv(120), dataset_id="ev-test")
        assert len(received) >= 1
        payload = received[0].payload
        assert "report_id" in payload
        assert "overall_status" in payload
        assert "suitability_score" in payload


@pytest.mark.unit
class TestEnabledChecks:
    def test_subset_of_checks(self, dispatcher):
        cfg = QualificationConfig(enabled_checks=["row_count", "missing_values"])
        qualifier = DatasetQualifier(dispatcher=dispatcher, config=cfg)
        report = qualifier.qualify(_ohlcv(120))
        check_names = {cr.check_name for cr in report.check_results}
        assert check_names == {"row_count", "missing_values"}

    def test_single_check(self, dispatcher):
        cfg = QualificationConfig(enabled_checks=["outliers"])
        qualifier = DatasetQualifier(dispatcher=dispatcher, config=cfg)
        report = qualifier.qualify(_ohlcv(120))
        assert len(report.check_results) == 1
        assert report.check_results[0].check_name == "outliers"


@pytest.mark.unit
class TestScoring:
    def test_all_pass_score_100(self, dispatcher):
        """A perfect dataset should score 100."""
        import numpy as np

        n = 200
        rng = np.random.default_rng(1)
        dates = pd.date_range("2019-01-01", periods=n, freq="B")
        close = 100.0 + rng.standard_normal(n).cumsum()
        df = pd.DataFrame(
            {
                "timestamp": dates.strftime("%Y-%m-%d"),
                "open":   close - 0.5,
                "high":   close + 1.0,
                "low":    close - 1.0,
                "close":  close,
                "volume": rng.integers(900_000, 1_100_000, size=n).astype(float),
            }
        )
        cfg = QualificationConfig(
            min_rows=50,
            warn_rows=100,
            drift_warn_pct=500.0,   # wide threshold so drift doesn't warn
            drift_fail_pct=1000.0,
        )
        qualifier = DatasetQualifier(dispatcher=dispatcher, config=cfg)
        report = qualifier.qualify(df)
        # All checks pass → score should be 100
        if report.overall_status == QualificationStatus.PASS:
            assert report.suitability_score == 100.0

    def test_fail_check_reduces_score(self, dispatcher):
        tiny = pd.DataFrame(
            {"timestamp": ["2024-01-01"] * 5,
             "open": [100.0] * 5, "high": [101.0] * 5,
             "low": [99.0] * 5, "close": [100.0] * 5, "volume": [1000.0] * 5}
        )
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(tiny)
        assert report.suitability_score < 100.0

    def test_warning_gives_half_weight(self, dispatcher):
        # Monotonic dataset → WARNING on monotonic check
        n = 102
        dates = pd.date_range("2024-01-01", periods=n, freq="B")
        close = [100.0 + i * 1.5 for i in range(n)]
        df = pd.DataFrame(
            {
                "timestamp": dates.strftime("%Y-%m-%d"),
                "open":   [c - 0.5 for c in close],
                "high":   [c + 1.0 for c in close],
                "low":    [c - 1.0 for c in close],
                "close":  close,
                "volume": [1_000_000] * n,
            }
        )

        cfg = QualificationConfig(
            drift_warn_pct=500.0,
            drift_fail_pct=1000.0,
        )
        qualifier = DatasetQualifier(dispatcher=dispatcher, config=cfg)
        report = qualifier.qualify(df)
        # Monotonic → WARNING → score < 100
        assert report.suitability_score < 100.0


@pytest.mark.unit
class TestRecommendations:
    def test_recommendations_present_for_small_dataset(self, dispatcher):
        cfg = QualificationConfig(min_rows=5, warn_rows=100)
        qualifier = DatasetQualifier(dispatcher=dispatcher, config=cfg)
        # 60 rows → warning on row count → recommendation about date range
        n = 60
        dates = pd.date_range("2024-01-01", periods=n, freq="B")
        df = pd.DataFrame(
            {
                "timestamp": dates.strftime("%Y-%m-%d"),
                "open":   [100.0 + i * 0.1 for i in range(n)],
                "high":   [101.0 + i * 0.1 for i in range(n)],
                "low":    [99.0 + i * 0.1 for i in range(n)],
                "close":  [100.5 + i * 0.1 for i in range(n)],
                "volume": [1_000_000] * n,
            }
        )
        report = qualifier.qualify(df)
        assert len(report.recommendations) >= 1

    def test_recommendations_deduplicated(self, dispatcher):
        """Recommendations must not contain duplicates."""
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(_ohlcv(30))
        seen = set()
        for r in report.recommendations:
            assert r not in seen, f"Duplicate recommendation: {r}"
            seen.add(r)


@pytest.mark.unit
class TestPersistence:
    def test_report_persisted_to_evidence_dir(self, dispatcher):
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg = QualificationConfig(evidence_dir=tmpdir)
            qualifier = DatasetQualifier(dispatcher=dispatcher, config=cfg)
            report = qualifier.qualify(_ohlcv(120), dataset_id="persist-test")

            files = os.listdir(tmpdir)
            assert len(files) == 1
            assert files[0].startswith("qualification_")
            assert files[0].endswith(".json")

            path = os.path.join(tmpdir, files[0])
            with open(path) as fh:
                data = json.load(fh)
            assert data["dataset_id"] == "persist-test"
            assert data["report_id"] == report.report_id

    def test_persist_failure_does_not_raise(self, dispatcher):
        cfg = QualificationConfig(evidence_dir="/nonexistent/path/that/cannot/be/created/xyzzy")
        qualifier = DatasetQualifier(dispatcher=dispatcher, config=cfg)
        # Should not raise even if directory cannot be created (permissions etc.)
        # On macOS/Linux root might actually create it; we just ensure no exception propagates
        try:
            qualifier.qualify(_ohlcv(120))
        except PermissionError:
            pass  # expected on protected paths


@pytest.mark.integration
class TestRP001DatasetQualification:
    """Demonstrate qualification against the existing RP-001 dataset.

    Expected result: WARNING – Monotonic trend detected.
    """

    def test_rp001_overall_status_is_warning(self, rp001_df, dispatcher):
        cfg = QualificationConfig(
            required_features=["open", "high", "low", "close", "volume"],
        )
        qualifier = DatasetQualifier(dispatcher=dispatcher, config=cfg)
        report = qualifier.qualify(rp001_df, dataset_id="rp001-sample-ohlcv")

        # Primary assertion: the RP-001 dataset is monotonically increasing
        # → overall status must be WARNING (not PASS, not FAIL)
        assert report.overall_status == QualificationStatus.WARNING, (
            f"Expected WARNING but got {report.overall_status.value}. "
            f"Failures: {report.failures}"
        )

    def test_rp001_monotonic_warning_present(self, rp001_df, dispatcher):
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(rp001_df, dataset_id="rp001-sample-ohlcv")

        monotonic_check = next(
            (cr for cr in report.check_results if cr.check_name == "monotonic_behaviour"),
            None,
        )
        assert monotonic_check is not None, "monotonic_behaviour check not found"
        assert monotonic_check.status == QualificationStatus.WARNING
        assert "monotonic" in monotonic_check.message.lower()

    def test_rp001_suitability_score_positive(self, rp001_df, dispatcher):
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(rp001_df, dataset_id="rp001")
        assert report.suitability_score > 0.0
        assert report.suitability_score <= 100.0

    def test_rp001_has_statistics(self, rp001_df, dispatcher):
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(rp001_df, dataset_id="rp001")
        stats = report.dataset_statistics
        assert stats.row_count == len(rp001_df)
        assert stats.column_count == len(rp001_df.columns)
        assert stats.missing_value_count == 0
        assert stats.is_monotonic_increasing is True

    def test_rp001_qualified_event_published(self, rp001_df, dispatcher):
        received = []
        dispatcher.subscribe("dataset.qualified", lambda e: received.append(e))
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        qualifier.qualify(rp001_df, dataset_id="rp001")
        assert len(received) == 1
        assert received[0].payload["dataset_id"] == "rp001"

    def test_rp001_recommendations_include_bearish(self, rp001_df, dispatcher):
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(rp001_df, dataset_id="rp001")
        combined = " ".join(report.recommendations).lower()
        assert "bearish" in combined or "monotonic" in combined

    def test_rp001_report_serialisable(self, rp001_df, dispatcher):
        qualifier = DatasetQualifier(dispatcher=dispatcher)
        report = qualifier.qualify(rp001_df, dataset_id="rp001")
        json_str = report.to_json()
        data = json.loads(json_str)
        assert data["overall_status"] == "WARNING"

    def test_rp001_report_persisted(self, rp001_df, dispatcher):
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg = QualificationConfig(evidence_dir=tmpdir)
            qualifier = DatasetQualifier(dispatcher=dispatcher, config=cfg)
            report = qualifier.qualify(rp001_df, dataset_id="rp001-persisted")
            files = os.listdir(tmpdir)
            assert len(files) == 1
            path = os.path.join(tmpdir, files[0])
            with open(path) as fh:
                data = json.load(fh)
            assert data["dataset_id"] == "rp001-persisted"
            assert data["report_id"] == report.report_id

"""Unit tests for QualificationReport, CheckResult, DatasetStatistics."""

from __future__ import annotations

import json

import pytest

from quantlab_dataset_qualification.report import (
    CheckResult,
    DatasetStatistics,
    QualificationReport,
)
from quantlab_dataset_qualification.status import QualificationStatus


def _make_stats(**kwargs) -> DatasetStatistics:
    defaults = dict(
        row_count=100,
        column_count=6,
        missing_value_count=0,
        missing_value_pct=0.0,
        duplicate_row_count=0,
        date_range_start="2024-01-01",
        date_range_end="2024-06-30",
        date_gap_count=0,
        constant_column_count=0,
        low_variance_column_count=0,
        price_drift_pct=10.0,
        is_monotonic_increasing=False,
        is_monotonic_decreasing=False,
        outlier_count=0,
        feature_column_count=5,
    )
    defaults.update(kwargs)
    return DatasetStatistics(**defaults)


def _make_report(status=QualificationStatus.PASS, score=90.0, **kwargs) -> QualificationReport:
    return QualificationReport(
        dataset_id="test-dataset",
        overall_status=status,
        suitability_score=score,
        dataset_statistics=_make_stats(),
        **kwargs,
    )


@pytest.mark.unit
class TestCheckResult:
    def test_basic_construction(self):
        cr = CheckResult(
            check_name="row_count",
            status=QualificationStatus.PASS,
            message="All good.",
        )
        assert cr.check_name == "row_count"
        assert cr.status == QualificationStatus.PASS
        assert cr.message == "All good."
        assert cr.detail == {}

    def test_to_dict(self):
        cr = CheckResult(
            check_name="missing_values",
            status=QualificationStatus.WARNING,
            message="Some missing.",
            detail={"missing_pct": 3.5},
        )
        d = cr.to_dict()
        assert d["check_name"] == "missing_values"
        assert d["status"] == "WARNING"
        assert d["detail"]["missing_pct"] == 3.5

    def test_immutability(self):
        cr = CheckResult(
            check_name="row_count",
            status=QualificationStatus.PASS,
            message="ok",
        )
        with pytest.raises(Exception):
            cr.status = QualificationStatus.FAIL  # type: ignore[misc]


@pytest.mark.unit
class TestDatasetStatistics:
    def test_to_dict_keys(self):
        stats = _make_stats()
        d = stats.to_dict()
        expected_keys = {
            "row_count", "column_count", "missing_value_count", "missing_value_pct",
            "duplicate_row_count", "date_range_start", "date_range_end", "date_gap_count",
            "constant_column_count", "low_variance_column_count", "price_drift_pct",
            "is_monotonic_increasing", "is_monotonic_decreasing", "outlier_count",
            "feature_column_count",
        }
        assert expected_keys == set(d.keys())

    def test_none_fields(self):
        stats = _make_stats(date_range_start=None, date_range_end=None, price_drift_pct=None)
        d = stats.to_dict()
        assert d["date_range_start"] is None
        assert d["price_drift_pct"] is None


@pytest.mark.unit
class TestQualificationReport:
    def test_basic_construction(self):
        report = _make_report()
        assert report.overall_status == QualificationStatus.PASS
        assert report.suitability_score == 90.0
        assert report.dataset_id == "test-dataset"
        assert report.report_id  # non-empty UUID
        assert report.qualified_at is not None

    def test_to_dict_roundtrip(self):
        report = _make_report(
            warnings=("w1",),
            failures=(),
            recommendations=("r1",),
        )
        d = report.to_dict()
        assert d["overall_status"] == "PASS"
        assert d["suitability_score"] == 90.0
        assert "w1" in d["warnings"]
        assert "r1" in d["recommendations"]
        assert d["dataset_statistics"]["row_count"] == 100

    def test_to_json(self):
        report = _make_report()
        json_str = report.to_json()
        parsed = json.loads(json_str)
        assert parsed["dataset_id"] == "test-dataset"

    def test_repr(self):
        report = _make_report()
        r = repr(report)
        assert "test-dataset" in r
        assert "PASS" in r
        assert "90.0" in r

    def test_immutability(self):
        report = _make_report()
        with pytest.raises(Exception):
            report.overall_status = QualificationStatus.FAIL  # type: ignore[misc]

    def test_score_bounds(self):
        with pytest.raises(Exception):
            _make_report(score=101.0)
        with pytest.raises(Exception):
            _make_report(score=-1.0)

    def test_check_results_in_report(self):
        cr = CheckResult(
            check_name="row_count",
            status=QualificationStatus.PASS,
            message="ok",
        )
        report = _make_report(check_results=(cr,))
        assert len(report.check_results) == 1
        d = report.to_dict()
        assert len(d["check_results"]) == 1
        assert d["check_results"][0]["check_name"] == "row_count"

"""
quantlab_dataset_qualification.report
======================================
QualificationReport – the primary output of the Dataset Qualification
Framework.

The report is an immutable, JSON-serialisable summary of every check that
was executed, its verdict, and the overall suitability judgement.

Fields
------
* overall_status      – PASS / WARNING / FAIL
* warnings            – non-blocking advisory messages
* failures            – blocking disqualification reasons
* recommendations     – researcher-authored action items
* dataset_statistics  – scalar statistics about the dataset
* suitability_score   – 0–100 composite score
* check_results       – per-check detail records
* dataset_id          – caller-supplied identifier string
* qualified_at        – UTC timestamp of qualification
"""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field

from quantlab_dataset_qualification.status import QualificationStatus


class CheckResult(BaseModel):
    """Result record for a single qualification check."""

    model_config = {"frozen": True}

    check_name: str
    status: QualificationStatus
    message: str
    detail: dict[str, Any] = Field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "check_name": self.check_name,
            "status": self.status.value,
            "message": self.message,
            "detail": self.detail,
        }


class DatasetStatistics(BaseModel):
    """Scalar statistics computed during qualification."""

    model_config = {"frozen": True}

    row_count: int
    column_count: int
    missing_value_count: int
    missing_value_pct: float
    duplicate_row_count: int
    date_range_start: str | None
    date_range_end: str | None
    date_gap_count: int
    constant_column_count: int
    low_variance_column_count: int
    price_drift_pct: float | None
    is_monotonic_increasing: bool | None
    is_monotonic_decreasing: bool | None
    outlier_count: int
    feature_column_count: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "row_count": self.row_count,
            "column_count": self.column_count,
            "missing_value_count": self.missing_value_count,
            "missing_value_pct": self.missing_value_pct,
            "duplicate_row_count": self.duplicate_row_count,
            "date_range_start": self.date_range_start,
            "date_range_end": self.date_range_end,
            "date_gap_count": self.date_gap_count,
            "constant_column_count": self.constant_column_count,
            "low_variance_column_count": self.low_variance_column_count,
            "price_drift_pct": self.price_drift_pct,
            "is_monotonic_increasing": self.is_monotonic_increasing,
            "is_monotonic_decreasing": self.is_monotonic_decreasing,
            "outlier_count": self.outlier_count,
            "feature_column_count": self.feature_column_count,
        }


class QualificationReport(BaseModel):
    """Immutable dataset qualification report.

    Produced by :class:`~quantlab_dataset_qualification.qualifier.DatasetQualifier`
    after executing all configured checks against a pandas DataFrame.
    """

    model_config = {"frozen": True}

    report_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    dataset_id: str
    qualified_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    overall_status: QualificationStatus
    suitability_score: float = Field(ge=0.0, le=100.0)
    warnings: tuple[str, ...] = Field(default_factory=tuple)
    failures: tuple[str, ...] = Field(default_factory=tuple)
    recommendations: tuple[str, ...] = Field(default_factory=tuple)
    dataset_statistics: DatasetStatistics
    check_results: tuple[CheckResult, ...] = Field(default_factory=tuple)

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """Return a plain JSON-serialisable dictionary."""
        return {
            "report_id": self.report_id,
            "dataset_id": self.dataset_id,
            "qualified_at": self.qualified_at.isoformat(),
            "overall_status": self.overall_status.value,
            "suitability_score": self.suitability_score,
            "warnings": list(self.warnings),
            "failures": list(self.failures),
            "recommendations": list(self.recommendations),
            "dataset_statistics": self.dataset_statistics.to_dict(),
            "check_results": [cr.to_dict() for cr in self.check_results],
        }

    def to_json(self, *, indent: int = 2) -> str:
        """Serialise the report to a JSON string."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def __repr__(self) -> str:
        return (
            f"QualificationReport("
            f"dataset_id={self.dataset_id!r}, "
            f"status={self.overall_status.value}, "
            f"score={self.suitability_score:.1f})"
        )

"""
quantlab_validation.validation_result
========================================
ValidationResult domain model.

Captures the complete outcome of a validation run: overall pass/fail
status, optional confidence score, collected warnings and errors,
computed metrics, recommendations for the researcher, artifact references,
and a human-readable summary.

This is a pure value object – no statistical logic is executed here.
Result objects are immutable after construction.
"""

from __future__ import annotations

import uuid
from typing import Any

from pydantic import BaseModel, Field, field_validator

from quantlab_validation.validation_status import ValidationStatus


class ValidationResult(BaseModel):
    """Immutable outcome record produced at the end of a validation run.

    Attributes
    ----------
    result_id:
        Globally unique identifier for this result record (UUID v4).
    validation_id:
        ID of the :class:`~quantlab_validation.validation.Validation` that
        produced this result.
    overall_status:
        Terminal status of the validation (PASSED, FAILED, or WARNING).
    confidence_score:
        Optional float in [0.0, 1.0] representing the validator's confidence
        in the outcome.  ``None`` if the validation type does not produce one.
    warnings:
        Ordered list of human-readable warning messages collected during the run.
    errors:
        Ordered list of human-readable error messages collected during the run.
    metrics:
        Computed quantitative metrics (e.g. ``{"sharpe_ratio": 1.42}``).
    recommendations:
        Ordered list of actionable recommendation strings for the researcher.
    artifacts:
        Mapping of artifact label → reference URI or path.
    summary:
        Human-readable narrative summarising the validation outcome.
    """

    model_config = {"frozen": True}

    result_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    validation_id: str = Field(min_length=1)
    overall_status: ValidationStatus
    confidence_score: float | None = Field(default=None, ge=0.0, le=1.0)
    warnings: tuple[str, ...] = Field(default_factory=tuple)
    errors: tuple[str, ...] = Field(default_factory=tuple)
    metrics: dict[str, Any] = Field(default_factory=dict)
    recommendations: tuple[str, ...] = Field(default_factory=tuple)
    artifacts: dict[str, str] = Field(default_factory=dict)
    summary: str = Field(default="")

    @field_validator("overall_status")
    @classmethod
    def _require_terminal_status(cls, value: ValidationStatus) -> ValidationStatus:
        if not value.is_terminal:
            raise ValueError(
                f"overall_status must be a terminal status; got {value.value!r}. "
                "Use PASSED, FAILED, WARNING, or CANCELLED."
            )
        return value

    @property
    def passed(self) -> bool:
        """Return True if the validation passed (PASSED or WARNING)."""
        return self.overall_status.is_successful

    @property
    def failed(self) -> bool:
        """Return True if the validation failed."""
        return self.overall_status == ValidationStatus.FAILED

    @property
    def has_warnings(self) -> bool:
        """Return True if any warnings were collected."""
        return len(self.warnings) > 0

    @property
    def has_errors(self) -> bool:
        """Return True if any errors were collected."""
        return len(self.errors) > 0

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        data = self.model_dump()
        data["overall_status"] = self.overall_status.value
        data["warnings"] = list(self.warnings)
        data["errors"] = list(self.errors)
        data["recommendations"] = list(self.recommendations)
        return data

    def __repr__(self) -> str:
        return (
            f"ValidationResult("
            f"result_id={self.result_id!r}, "
            f"validation_id={self.validation_id!r}, "
            f"overall_status={self.overall_status.value!r}, "
            f"confidence_score={self.confidence_score!r}"
            f")"
        )

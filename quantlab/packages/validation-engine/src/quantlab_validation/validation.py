"""
quantlab_validation.validation
================================
Validation domain model.

A Validation is the central lifecycle entity in the validation domain.  It
is created from a :class:`~quantlab_validation.validation_request.ValidationRequest`,
progresses through a defined status lifecycle, and accumulates a
:class:`~quantlab_validation.validation_result.ValidationResult` upon
completion.

The model is immutable after construction; all state transitions produce
new instances via :meth:`with_status`.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from quantlab_validation.validation_metadata import ValidationMetadata
from quantlab_validation.validation_request import ValidationType
from quantlab_validation.validation_result import ValidationResult
from quantlab_validation.validation_status import ValidationStatus


class Validation(BaseModel):
    """Immutable lifecycle entity representing a single validation run.

    Attributes
    ----------
    validation_id:
        Globally unique identifier (UUID v4).
    request_id:
        ID of the originating :class:`~quantlab_validation.validation_request.ValidationRequest`.
    experiment_id:
        ID of the experiment being validated.
    evidence_id:
        ID of the evidence artefact under validation.
    validation_type:
        The strategy applied to this validation.
    validator_version:
        Semantic version of the validator implementation used.
    created_at:
        UTC timestamp when the validation entity was created.
    started_at:
        UTC timestamp when execution began.  ``None`` until started.
    completed_at:
        UTC timestamp when execution finished.  ``None`` until complete.
    status:
        Current lifecycle status.
    metadata:
        Reproducibility context snapshot.  ``None`` until attached.
    result:
        Outcome record.  ``None`` until the validation completes.
    """

    model_config = {"frozen": True}

    validation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    request_id: str = Field(min_length=1)
    experiment_id: str = Field(min_length=1)
    evidence_id: str = Field(min_length=1)
    validation_type: ValidationType
    validator_version: str = Field(default="1.0.0", min_length=1)
    created_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    started_at: datetime | None = Field(default=None)
    completed_at: datetime | None = Field(default=None)
    status: ValidationStatus = Field(default=ValidationStatus.CREATED)
    metadata: ValidationMetadata | None = Field(default=None)
    result: ValidationResult | None = Field(default=None)

    @field_validator("created_at")
    @classmethod
    def _require_aware_created_at(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("created_at must be timezone-aware (UTC).")
        return value

    @field_validator("started_at")
    @classmethod
    def _require_aware_started_at(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("started_at must be timezone-aware (UTC).")
        return value

    @field_validator("completed_at")
    @classmethod
    def _require_aware_completed_at(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("completed_at must be timezone-aware (UTC).")
        return value

    # ------------------------------------------------------------------
    # Immutable update helpers
    # ------------------------------------------------------------------

    def with_status(self, status: ValidationStatus) -> Validation:
        """Return a new Validation with the given status (immutable update)."""
        return self.model_copy(update={"status": status})

    def with_started(self, started_at: datetime | None = None) -> Validation:
        """Return a new Validation marked as RUNNING with *started_at* set.

        Parameters
        ----------
        started_at:
            UTC timestamp.  Defaults to now.
        """
        ts = started_at or datetime.now(tz=UTC)
        return self.model_copy(update={"status": ValidationStatus.RUNNING, "started_at": ts})

    def with_completed(
        self,
        result: ValidationResult,
        completed_at: datetime | None = None,
    ) -> Validation:
        """Return a new Validation marked complete with *result* attached.

        Parameters
        ----------
        result:
            The :class:`~quantlab_validation.validation_result.ValidationResult`
            produced by the validator.
        completed_at:
            UTC timestamp.  Defaults to now.
        """
        ts = completed_at or datetime.now(tz=UTC)
        return self.model_copy(
            update={
                "status": result.overall_status,
                "completed_at": ts,
                "result": result,
            }
        )

    def with_metadata(self, metadata: ValidationMetadata) -> Validation:
        """Return a new Validation with *metadata* attached."""
        return self.model_copy(update={"metadata": metadata})

    # ------------------------------------------------------------------
    # Convenience properties
    # ------------------------------------------------------------------

    @property
    def is_complete(self) -> bool:
        """Return True if the validation has reached a terminal state."""
        return self.status.is_terminal

    @property
    def is_running(self) -> bool:
        """Return True if the validation is currently executing."""
        return self.status == ValidationStatus.RUNNING

    @property
    def passed(self) -> bool:
        """Return True if the validation outcome is successful."""
        return self.status.is_successful

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary (timestamps as ISO strings)."""
        data = self.model_dump()
        data["created_at"] = self.created_at.isoformat()
        data["started_at"] = self.started_at.isoformat() if self.started_at else None
        data["completed_at"] = self.completed_at.isoformat() if self.completed_at else None
        data["status"] = self.status.value
        data["validation_type"] = self.validation_type.value
        if self.metadata is not None:
            data["metadata"] = self.metadata.to_dict()
        if self.result is not None:
            data["result"] = self.result.to_dict()
        return data

    def __repr__(self) -> str:
        return (
            f"Validation("
            f"validation_id={self.validation_id!r}, "
            f"validation_type={self.validation_type.value!r}, "
            f"status={self.status.value!r}"
            f")"
        )

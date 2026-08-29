"""
quantlab_validation.validation_request
========================================
ValidationRequest domain model.

A ValidationRequest is the immutable intent record that initiates a
validation run.  It captures who requested the validation, what
experiment and evidence artefact are to be validated, and any
parameterisation required by the chosen validation strategy.

No statistical logic is performed here – the request is a pure value
object that travels through the system until a validator picks it up.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class ValidationType(StrEnum):
    """Supported validation strategy identifiers.

    Future validators implement these types without API changes.
    """

    WALK_FORWARD = "WALK_FORWARD"
    TRAIN_TEST = "TRAIN_TEST"
    TIME_SERIES = "TIME_SERIES"
    BIAS_DETECTION = "BIAS_DETECTION"
    CONFIDENCE = "CONFIDENCE"
    CUSTOM = "CUSTOM"


class ValidationRequest(BaseModel):
    """Immutable, typed representation of a validation request.

    Attributes
    ----------
    request_id:
        Globally unique identifier for this request (UUID v4).
    experiment_id:
        ID of the experiment whose outputs are being validated.
    evidence_id:
        ID of the evidence artefact associated with this validation.
    validation_type:
        The validation strategy to apply.
    requested_by:
        Identifier of the user or service that originated this request.
    requested_at:
        UTC timestamp when the request was submitted.
    parameters:
        Strategy-specific parameterisation key/value pairs.
    notes:
        Optional free-text notes or rationale for the validation.
    """

    model_config = {"frozen": True}

    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    experiment_id: str = Field(min_length=1)
    evidence_id: str = Field(min_length=1)
    validation_type: ValidationType
    requested_by: str = Field(min_length=1)
    requested_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    parameters: dict[str, Any] = Field(default_factory=dict)
    notes: str = Field(default="")

    @field_validator("requested_at")
    @classmethod
    def _require_aware_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("requested_at must be timezone-aware (UTC).")
        return value

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        data = self.model_dump()
        data["requested_at"] = self.requested_at.isoformat()
        data["validation_type"] = self.validation_type.value
        return data

    def __repr__(self) -> str:
        return (
            f"ValidationRequest("
            f"request_id={self.request_id!r}, "
            f"experiment_id={self.experiment_id!r}, "
            f"validation_type={self.validation_type.value!r}"
            f")"
        )

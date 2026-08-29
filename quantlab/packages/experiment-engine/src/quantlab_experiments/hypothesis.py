"""
quantlab_experiments.hypothesis
================================
Hypothesis domain model.

A Hypothesis is the scientific premise that an experiment is designed to
test.  It is immutable after creation – any revision requires a new
Hypothesis with a new ID, preserving the audit trail.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator


class Hypothesis(BaseModel):
    """Immutable, typed representation of a research hypothesis.

    Attributes
    ----------
    id:
        Globally unique identifier (UUID v4 string).
    title:
        Short, human-readable title (max 200 characters).
    description:
        Full narrative description of the hypothesis.
    author:
        Name or identifier of the researcher who formulated the hypothesis.
    created_at:
        UTC timestamp when the hypothesis was created.
    tags:
        Categorical labels for filtering and grouping.
    assumptions:
        List of explicit assumptions the hypothesis relies upon.
    expected_outcomes:
        Concrete, observable outcomes predicted if the hypothesis holds.
    success_criteria:
        Measurable thresholds or conditions that define a successful test.
    """

    model_config = {"frozen": True}

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    author: str = Field(min_length=1)
    created_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    tags: tuple[str, ...] = Field(default_factory=tuple)
    assumptions: tuple[str, ...] = Field(default_factory=tuple)
    expected_outcomes: tuple[str, ...] = Field(default_factory=tuple)
    success_criteria: tuple[str, ...] = Field(default_factory=tuple)

    @field_validator("created_at")
    @classmethod
    def _require_aware_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("created_at must be timezone-aware (UTC).")
        return value

    @field_validator("tags", "assumptions", "expected_outcomes", "success_criteria", mode="before")
    @classmethod
    def _coerce_to_tuple(cls, value: Any) -> tuple[str, ...]:
        if isinstance(value, (list, tuple)):
            return tuple(str(v) for v in value)
        raise ValueError("Field must be a list or tuple of strings.")

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        data = self.model_dump()
        data["created_at"] = self.created_at.isoformat()
        data["tags"] = list(self.tags)
        data["assumptions"] = list(self.assumptions)
        data["expected_outcomes"] = list(self.expected_outcomes)
        data["success_criteria"] = list(self.success_criteria)
        return data

    def __repr__(self) -> str:
        return f"Hypothesis(id={self.id!r}, title={self.title!r}, author={self.author!r})"

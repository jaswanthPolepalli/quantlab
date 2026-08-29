"""
quantlab_knowledge.relationships
=================================
Relationship model for the Knowledge Graph.

Supported relationship types:
* supports        – evidence supports a hypothesis / knowledge object
* contradicts     – evidence contradicts
* extends         – this knowledge extends another
* duplicates      – this knowledge is a duplicate of another
* derived_from    – this knowledge was derived from another artefact
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator

from quantlab_knowledge.exceptions import RelationshipError


class RelationshipType(StrEnum):
    """Allowed directed relationship types between graph nodes."""

    SUPPORTS = "supports"
    CONTRADICTS = "contradicts"
    EXTENDS = "extends"
    DUPLICATES = "duplicates"
    DERIVED_FROM = "derived_from"


class Relationship(BaseModel):
    """An immutable directed edge in the Knowledge Graph.

    Attributes
    ----------
    relationship_id:
        Globally unique identifier.
    source_id:
        ID of the source node (any knowledge / evidence / experiment ID).
    target_id:
        ID of the target node.
    relationship_type:
        The semantic type of the directed edge.
    confidence:
        How confident we are in this relationship (0.0–1.0).
    notes:
        Optional human-readable annotation.
    created_at:
        UTC timestamp when the relationship was recorded.
    """

    model_config = {"frozen": True}

    relationship_id: str = Field(default_factory=lambda: __import__("uuid").uuid4().__str__())
    source_id: str = Field(min_length=1)
    target_id: str = Field(min_length=1)
    relationship_type: RelationshipType
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    notes: str = ""
    created_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))

    @field_validator("created_at")
    @classmethod
    def _require_tz(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            raise ValueError("created_at must be timezone-aware (UTC).")
        return v

    @model_validator(mode="after")
    def _no_self_loop(self) -> "Relationship":
        if self.source_id == self.target_id:
            raise RelationshipError(
                f"Self-loop not allowed: source_id == target_id == {self.source_id!r}"
            )
        return self

    def to_dict(self) -> dict[str, Any]:
        return {
            "relationship_id": self.relationship_id,
            "source_id": self.source_id,
            "target_id": self.target_id,
            "relationship_type": self.relationship_type.value,
            "confidence": self.confidence,
            "notes": self.notes,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self) -> str:
        return (
            f"Relationship({self.source_id!r} --{self.relationship_type.value}--> "
            f"{self.target_id!r})"
        )

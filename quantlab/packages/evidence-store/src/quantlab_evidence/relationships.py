"""
quantlab_evidence.relationships
================================
Evidence relationship model.

Relationships are directed, typed edges between evidence records.
They form the semantic graph layer that enables the future Knowledge
Graph integration described in the README.

Supported relationship types
-----------------------------
SUPPORTS      – this evidence supports another
CONTRADICTS   – this evidence contradicts another
EXTENDS       – this evidence extends / builds upon another
DUPLICATES    – this evidence duplicates another (redundant)
DERIVED_FROM  – this evidence was derived from another
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class RelationshipType(StrEnum):
    """Typed vocabulary of evidence relationships."""

    SUPPORTS = "supports"
    CONTRADICTS = "contradicts"
    EXTENDS = "extends"
    DUPLICATES = "duplicates"
    DERIVED_FROM = "derived_from"


class EvidenceRelationship(BaseModel):
    """A directed, typed relationship between two evidence records.

    Attributes
    ----------
    from_evidence_id:
        The source evidence record (the one that *has* this relationship).
    to_evidence_id:
        The target evidence record.
    relationship_type:
        Semantic type of the relationship.
    notes:
        Optional free-form description of why this relationship was asserted.
    metadata:
        Arbitrary key/value context for the relationship.
    """

    model_config = {"frozen": True}

    from_evidence_id: str = Field(min_length=1)
    to_evidence_id: str = Field(min_length=1)
    relationship_type: RelationshipType
    notes: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("to_evidence_id")
    @classmethod
    def _not_self_referential(cls, value: str, info: Any) -> str:
        from_id = (info.data or {}).get("from_evidence_id", "")
        if from_id and value == from_id:
            raise ValueError("A relationship cannot point to itself.")
        return value

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        return {
            "from_evidence_id": self.from_evidence_id,
            "to_evidence_id": self.to_evidence_id,
            "relationship_type": self.relationship_type.value,
            "notes": self.notes,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "EvidenceRelationship":
        """Deserialise from a plain dictionary."""
        return cls(
            from_evidence_id=data["from_evidence_id"],
            to_evidence_id=data["to_evidence_id"],
            relationship_type=RelationshipType(data["relationship_type"]),
            notes=data.get("notes", ""),
            metadata=data.get("metadata", {}),
        )

    def __repr__(self) -> str:
        return (
            f"EvidenceRelationship("
            f"{self.from_evidence_id!r} --[{self.relationship_type}]--> "
            f"{self.to_evidence_id!r})"
        )

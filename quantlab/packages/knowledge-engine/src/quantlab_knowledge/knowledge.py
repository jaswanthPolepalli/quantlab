"""
quantlab_knowledge.knowledge
=============================
Core domain model: KnowledgeObject.

A KnowledgeObject is the primary unit of institutional knowledge.  It is
immutable after construction; all mutations produce new instances.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from quantlab_knowledge.confidence import ConfidenceHistory
from quantlab_knowledge.exceptions import ConfidenceError


class KnowledgeObject(BaseModel):
    """Immutable institutional knowledge unit.

    Attributes
    ----------
    knowledge_id:
        Globally unique identifier (UUID v4).
    topic:
        Short human-readable label describing what this knowledge covers.
    hypothesis_ids:
        IDs of hypotheses this knowledge is derived from.
    experiment_ids:
        IDs of experiments that produced supporting data.
    evidence_ids:
        IDs of evidence artefacts supporting this knowledge.
    validation_ids:
        IDs of validation runs associated with this knowledge.
    confidence_history:
        Append-only confidence history.
    supporting_evidence:
        Subset of evidence_ids that positively support the knowledge.
    contradicting_evidence:
        Subset of evidence_ids that contradict the knowledge.
    recommendations:
        Deterministically generated action recommendations.
    tags:
        Free-form classification tags.
    created_at:
        UTC timestamp of first creation.
    updated_at:
        UTC timestamp of last update.
    """

    model_config = {"frozen": True}

    knowledge_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    topic: str = Field(min_length=1)
    hypothesis_ids: tuple[str, ...] = Field(default_factory=tuple)
    experiment_ids: tuple[str, ...] = Field(default_factory=tuple)
    evidence_ids: tuple[str, ...] = Field(default_factory=tuple)
    validation_ids: tuple[str, ...] = Field(default_factory=tuple)
    confidence_history: ConfidenceHistory = Field(default_factory=ConfidenceHistory)
    supporting_evidence: tuple[str, ...] = Field(default_factory=tuple)
    contradicting_evidence: tuple[str, ...] = Field(default_factory=tuple)
    recommendations: tuple[str, ...] = Field(default_factory=tuple)
    tags: tuple[str, ...] = Field(default_factory=tuple)
    created_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))

    @field_validator("created_at", "updated_at")
    @classmethod
    def _require_tz(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            raise ValueError("Timestamp must be timezone-aware (UTC).")
        return v

    # ------------------------------------------------------------------
    # Convenience properties
    # ------------------------------------------------------------------

    @property
    def current_confidence(self) -> float:
        """Return the current confidence value (most recent entry)."""
        return self.confidence_history.current_confidence

    @property
    def has_contradictions(self) -> bool:
        """Return True when contradicting evidence is present."""
        return len(self.contradicting_evidence) > 0

    # ------------------------------------------------------------------
    # Immutable update helpers
    # ------------------------------------------------------------------

    def _now(self) -> datetime:
        return datetime.now(tz=UTC)

    def add_hypothesis(self, hypothesis_id: str) -> "KnowledgeObject":
        """Return a new KnowledgeObject with *hypothesis_id* added."""
        if hypothesis_id in self.hypothesis_ids:
            return self
        return self.model_copy(
            update={
                "hypothesis_ids": (*self.hypothesis_ids, hypothesis_id),
                "updated_at": self._now(),
            }
        )

    def add_experiment(self, experiment_id: str) -> "KnowledgeObject":
        """Return a new KnowledgeObject with *experiment_id* added."""
        if experiment_id in self.experiment_ids:
            return self
        return self.model_copy(
            update={
                "experiment_ids": (*self.experiment_ids, experiment_id),
                "updated_at": self._now(),
            }
        )

    def add_evidence(self, evidence_id: str) -> "KnowledgeObject":
        """Return a new KnowledgeObject with *evidence_id* added."""
        if evidence_id in self.evidence_ids:
            return self
        return self.model_copy(
            update={
                "evidence_ids": (*self.evidence_ids, evidence_id),
                "updated_at": self._now(),
            }
        )

    def add_validation(self, validation_id: str) -> "KnowledgeObject":
        """Return a new KnowledgeObject with *validation_id* added."""
        if validation_id in self.validation_ids:
            return self
        return self.model_copy(
            update={
                "validation_ids": (*self.validation_ids, validation_id),
                "updated_at": self._now(),
            }
        )

    def add_supporting_evidence(self, evidence_id: str) -> "KnowledgeObject":
        """Return a new KnowledgeObject with *evidence_id* marked as supporting."""
        ev = self.add_evidence(evidence_id)
        if evidence_id in ev.supporting_evidence:
            return ev
        return ev.model_copy(
            update={
                "supporting_evidence": (*ev.supporting_evidence, evidence_id),
                "updated_at": self._now(),
            }
        )

    def add_contradicting_evidence(self, evidence_id: str) -> "KnowledgeObject":
        """Return a new KnowledgeObject with *evidence_id* marked as contradicting."""
        ev = self.add_evidence(evidence_id)
        if evidence_id in ev.contradicting_evidence:
            return ev
        return ev.model_copy(
            update={
                "contradicting_evidence": (*ev.contradicting_evidence, evidence_id),
                "updated_at": self._now(),
            }
        )

    def update_confidence(
        self,
        value: float,
        reason: str,
        *,
        evidence_id: str | None = None,
    ) -> "KnowledgeObject":
        """Return a new KnowledgeObject with updated confidence history.

        Raises
        ------
        ConfidenceError
            If *value* is outside [0.0, 1.0].
        """
        new_history = self.confidence_history.add_entry(
            value, reason, evidence_id=evidence_id
        )
        return self.model_copy(
            update={
                "confidence_history": new_history,
                "updated_at": self._now(),
            }
        )

    def add_tag(self, tag: str) -> "KnowledgeObject":
        """Return a new KnowledgeObject with *tag* added."""
        if tag in self.tags:
            return self
        return self.model_copy(
            update={
                "tags": (*self.tags, tag),
                "updated_at": self._now(),
            }
        )

    def with_recommendations(self, recommendations: tuple[str, ...]) -> "KnowledgeObject":
        """Return a new KnowledgeObject with *recommendations* replaced."""
        return self.model_copy(
            update={
                "recommendations": recommendations,
                "updated_at": self._now(),
            }
        )

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        return {
            "knowledge_id": self.knowledge_id,
            "topic": self.topic,
            "hypothesis_ids": list(self.hypothesis_ids),
            "experiment_ids": list(self.experiment_ids),
            "evidence_ids": list(self.evidence_ids),
            "validation_ids": list(self.validation_ids),
            "current_confidence": self.current_confidence,
            "confidence_history": self.confidence_history.to_list(),
            "supporting_evidence": list(self.supporting_evidence),
            "contradicting_evidence": list(self.contradicting_evidence),
            "recommendations": list(self.recommendations),
            "tags": list(self.tags),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def __repr__(self) -> str:
        return (
            f"KnowledgeObject("
            f"knowledge_id={self.knowledge_id!r}, "
            f"topic={self.topic!r}, "
            f"confidence={self.current_confidence:.3f})"
        )

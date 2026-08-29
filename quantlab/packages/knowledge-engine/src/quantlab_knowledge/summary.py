"""
quantlab_knowledge.summary
===========================
Summary views over the Knowledge Engine state.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from quantlab_knowledge.knowledge import KnowledgeObject
from quantlab_knowledge.graph import KnowledgeGraph
from quantlab_knowledge.timeline import ResearchTimeline
from quantlab_knowledge.relationships import RelationshipType


@dataclass(frozen=True)
class KnowledgeSummary:
    """Point-in-time summary of the entire knowledge base."""

    total_knowledge_objects: int
    total_relationships: int
    total_timeline_events: int
    average_confidence: float
    knowledge_with_contradictions: int
    knowledge_with_recommendations: int
    top_topics: tuple[str, ...]
    generated_at: datetime = field(default_factory=lambda: datetime.now(tz=UTC))

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_knowledge_objects": self.total_knowledge_objects,
            "total_relationships": self.total_relationships,
            "total_timeline_events": self.total_timeline_events,
            "average_confidence": round(self.average_confidence, 4),
            "knowledge_with_contradictions": self.knowledge_with_contradictions,
            "knowledge_with_recommendations": self.knowledge_with_recommendations,
            "top_topics": list(self.top_topics),
            "generated_at": self.generated_at.isoformat(),
        }

    def __repr__(self) -> str:
        return (
            f"KnowledgeSummary("
            f"objects={self.total_knowledge_objects}, "
            f"avg_confidence={self.average_confidence:.3f}, "
            f"contradictions={self.knowledge_with_contradictions})"
        )


@dataclass(frozen=True)
class KnowledgeObjectSummary:
    """Summary for a single :class:`~quantlab_knowledge.knowledge.KnowledgeObject`."""

    knowledge_id: str
    topic: str
    current_confidence: float
    confidence_entries: int
    hypothesis_count: int
    experiment_count: int
    evidence_count: int
    validation_count: int
    supporting_count: int
    contradicting_count: int
    recommendation_count: int
    tag_count: int
    has_contradictions: bool
    created_at: datetime
    updated_at: datetime

    def to_dict(self) -> dict[str, Any]:
        return {
            "knowledge_id": self.knowledge_id,
            "topic": self.topic,
            "current_confidence": self.current_confidence,
            "confidence_entries": self.confidence_entries,
            "hypothesis_count": self.hypothesis_count,
            "experiment_count": self.experiment_count,
            "evidence_count": self.evidence_count,
            "validation_count": self.validation_count,
            "supporting_count": self.supporting_count,
            "contradicting_count": self.contradicting_count,
            "recommendation_count": self.recommendation_count,
            "tag_count": self.tag_count,
            "has_contradictions": self.has_contradictions,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


def summarise_knowledge_object(knowledge: KnowledgeObject) -> KnowledgeObjectSummary:
    """Build a :class:`KnowledgeObjectSummary` from *knowledge*."""
    return KnowledgeObjectSummary(
        knowledge_id=knowledge.knowledge_id,
        topic=knowledge.topic,
        current_confidence=knowledge.current_confidence,
        confidence_entries=len(knowledge.confidence_history),
        hypothesis_count=len(knowledge.hypothesis_ids),
        experiment_count=len(knowledge.experiment_ids),
        evidence_count=len(knowledge.evidence_ids),
        validation_count=len(knowledge.validation_ids),
        supporting_count=len(knowledge.supporting_evidence),
        contradicting_count=len(knowledge.contradicting_evidence),
        recommendation_count=len(knowledge.recommendations),
        tag_count=len(knowledge.tags),
        has_contradictions=knowledge.has_contradictions,
        created_at=knowledge.created_at,
        updated_at=knowledge.updated_at,
    )


def summarise_engine(
    knowledge_objects: list[KnowledgeObject],
    graph: KnowledgeGraph,
    timeline: ResearchTimeline,
) -> KnowledgeSummary:
    """Build a :class:`KnowledgeSummary` from engine state."""
    total = len(knowledge_objects)
    confidences = [k.current_confidence for k in knowledge_objects if k.confidence_history.entries]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
    contradictions = sum(1 for k in knowledge_objects if k.has_contradictions)
    with_recs = sum(1 for k in knowledge_objects if k.recommendations)
    topics = tuple(k.topic for k in knowledge_objects[:10])
    return KnowledgeSummary(
        total_knowledge_objects=total,
        total_relationships=graph.edge_count,
        total_timeline_events=len(timeline),
        average_confidence=avg_confidence,
        knowledge_with_contradictions=contradictions,
        knowledge_with_recommendations=with_recs,
        top_topics=topics,
    )

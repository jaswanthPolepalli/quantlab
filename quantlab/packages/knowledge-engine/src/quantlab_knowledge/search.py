"""
quantlab_knowledge.search
==========================
Search interface for the Knowledge Engine.

Supports filtering :class:`~quantlab_knowledge.knowledge.KnowledgeObject`
by:
* topic (substring, case-insensitive)
* hypothesis_id
* experiment_id
* evidence_id
* validation_id
* tags (all-match or any-match)
* date range (created_at / updated_at)
* relationship type (requires a :class:`~quantlab_knowledge.graph.KnowledgeGraph`)

No full-text indexing, no embeddings.  Pure in-memory predicate evaluation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Any

from quantlab_knowledge.exceptions import SearchError

if TYPE_CHECKING:
    from quantlab_knowledge.graph import KnowledgeGraph
    from quantlab_knowledge.knowledge import KnowledgeObject
    from quantlab_knowledge.relationships import RelationshipType


@dataclass(frozen=True)
class SearchQuery:
    """Immutable search query descriptor.

    All fields are optional; an empty query matches everything.

    Parameters
    ----------
    topic:
        Case-insensitive substring match against ``topic``.
    hypothesis_id:
        Exact membership check in ``hypothesis_ids``.
    experiment_id:
        Exact membership check in ``experiment_ids``.
    evidence_id:
        Exact membership check in ``evidence_ids``.
    validation_id:
        Exact membership check in ``validation_ids``.
    tags:
        Tags to match.  Behaviour controlled by ``tags_match_all``.
    tags_match_all:
        When ``True`` (default), all *tags* must be present.
        When ``False``, any one tag is sufficient.
    created_after:
        Lower bound on ``created_at`` (inclusive).
    created_before:
        Upper bound on ``created_at`` (inclusive).
    updated_after:
        Lower bound on ``updated_at`` (inclusive).
    updated_before:
        Upper bound on ``updated_at`` (inclusive).
    min_confidence:
        Minimum current confidence (inclusive).
    max_confidence:
        Maximum current confidence (inclusive).
    relationship_type:
        Filter to knowledge objects that have at least one relationship of
        this type originating from or targeting them.
    relationship_node_id:
        When combined with *relationship_type*, restrict to relationships
        involving this specific node.
    """

    topic: str | None = None
    hypothesis_id: str | None = None
    experiment_id: str | None = None
    evidence_id: str | None = None
    validation_id: str | None = None
    tags: tuple[str, ...] = field(default_factory=tuple)
    tags_match_all: bool = True
    created_after: datetime | None = None
    created_before: datetime | None = None
    updated_after: datetime | None = None
    updated_before: datetime | None = None
    min_confidence: float | None = None
    max_confidence: float | None = None
    relationship_type: "RelationshipType | None" = None
    relationship_node_id: str | None = None


def _matches(knowledge: "KnowledgeObject", query: SearchQuery, graph: "KnowledgeGraph | None") -> bool:
    """Return True if *knowledge* satisfies all constraints in *query*."""
    if query.topic is not None:
        if query.topic.lower() not in knowledge.topic.lower():
            return False

    if query.hypothesis_id is not None:
        if query.hypothesis_id not in knowledge.hypothesis_ids:
            return False

    if query.experiment_id is not None:
        if query.experiment_id not in knowledge.experiment_ids:
            return False

    if query.evidence_id is not None:
        if query.evidence_id not in knowledge.evidence_ids:
            return False

    if query.validation_id is not None:
        if query.validation_id not in knowledge.validation_ids:
            return False

    if query.tags:
        existing_tags = {t.lower() for t in knowledge.tags}
        query_tags = {t.lower() for t in query.tags}
        if query.tags_match_all:
            if not query_tags.issubset(existing_tags):
                return False
        else:
            if not query_tags.intersection(existing_tags):
                return False

    if query.created_after is not None and knowledge.created_at < query.created_after:
        return False
    if query.created_before is not None and knowledge.created_at > query.created_before:
        return False
    if query.updated_after is not None and knowledge.updated_at < query.updated_after:
        return False
    if query.updated_before is not None and knowledge.updated_at > query.updated_before:
        return False

    confidence = knowledge.current_confidence
    if query.min_confidence is not None and confidence < query.min_confidence:
        return False
    if query.max_confidence is not None and confidence > query.max_confidence:
        return False

    if query.relationship_type is not None and graph is not None:
        kid = knowledge.knowledge_id
        outgoing = graph.relationships_from(kid)
        incoming = graph.relationships_to(kid)
        all_rels = outgoing + incoming
        type_filtered = [r for r in all_rels if r.relationship_type == query.relationship_type]
        if not type_filtered:
            return False
        if query.relationship_node_id is not None:
            node_id = query.relationship_node_id
            node_filtered = [
                r for r in type_filtered
                if r.source_id == node_id or r.target_id == node_id
            ]
            if not node_filtered:
                return False

    return True


def search(
    knowledge_objects: list["KnowledgeObject"],
    query: SearchQuery,
    *,
    graph: "KnowledgeGraph | None" = None,
    limit: int | None = None,
    offset: int = 0,
) -> list["KnowledgeObject"]:
    """Search *knowledge_objects* against *query*.

    Parameters
    ----------
    knowledge_objects:
        The collection to search (typically from the registry).
    query:
        A :class:`SearchQuery` describing the filters.
    graph:
        Optional :class:`~quantlab_knowledge.graph.KnowledgeGraph` used for
        relationship-based filtering.
    limit:
        Maximum number of results to return (``None`` = unlimited).
    offset:
        Number of leading results to skip (for pagination).

    Returns
    -------
    list[KnowledgeObject]
        Matching objects in registry-insertion order.

    Raises
    ------
    SearchError
        If *offset* is negative or *limit* is not positive.
    """
    if offset < 0:
        raise SearchError(f"offset must be >= 0, got {offset!r}")
    if limit is not None and limit <= 0:
        raise SearchError(f"limit must be > 0, got {limit!r}")

    results = [k for k in knowledge_objects if _matches(k, query, graph)]
    results = results[offset:]
    if limit is not None:
        results = results[:limit]
    return results

"""
quantlab_knowledge.knowledge_engine
=====================================
KnowledgeEngine – top-level orchestrator for the Knowledge Engine.

Responsibilities
----------------
* Ingest hypotheses, experiments, evidence, and validation results.
* Maintain the KnowledgeRegistry, KnowledgeGraph, ResearchTimeline.
* Re-generate recommendations on every knowledge update.
* Emit ``knowledge.created``, ``knowledge.updated``, and
  ``knowledge.relationship_added`` events via the Kernel event system.
* Use Kernel logging throughout.
* Persist all state to a filesystem directory.
"""

from __future__ import annotations

import json
import threading
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from kernel.events import Event, EventDispatcher
from kernel.logging import get_logger

from quantlab_knowledge.confidence import ConfidenceHistory
from quantlab_knowledge.exceptions import (
    DuplicateKnowledgeError,
    KnowledgeNotFoundError,
)
from quantlab_knowledge.graph import KnowledgeGraph
from quantlab_knowledge.knowledge import KnowledgeObject
from quantlab_knowledge.recommendations import generate_recommendations
from quantlab_knowledge.registry import KnowledgeRegistry
from quantlab_knowledge.relationships import Relationship, RelationshipType
from quantlab_knowledge.search import SearchQuery, search
from quantlab_knowledge.summary import (
    KnowledgeSummary,
    KnowledgeObjectSummary,
    summarise_engine,
    summarise_knowledge_object,
)
from quantlab_knowledge.timeline import ResearchTimeline, TimelineEvent, TimelinePhase

# ---------------------------------------------------------------------------
# Event type constants
# ---------------------------------------------------------------------------

EVT_KNOWLEDGE_CREATED: str = "knowledge.created"
EVT_KNOWLEDGE_UPDATED: str = "knowledge.updated"
EVT_RELATIONSHIP_ADDED: str = "knowledge.relationship_added"

_LOG = get_logger("quantlab.knowledge_engine")


class KnowledgeEngine:
    """Central orchestrator for the QuantLab Knowledge Engine.

    Parameters
    ----------
    data_dir:
        Root directory for filesystem persistence.
        Sub-paths are managed automatically.
    dispatcher:
        Optional :class:`~kernel.events.EventDispatcher`.
        If omitted a private dispatcher is created.
    source:
        Source identifier embedded in emitted events.
    """

    def __init__(
        self,
        data_dir: Path | str,
        *,
        dispatcher: EventDispatcher | None = None,
        source: str = "knowledge-engine",
    ) -> None:
        self._data_dir = Path(data_dir)
        self._data_dir.mkdir(parents=True, exist_ok=True)
        self._source = source
        self._dispatcher = dispatcher or EventDispatcher()
        self._registry = KnowledgeRegistry()
        self._graph = KnowledgeGraph()
        self._timeline = ResearchTimeline()
        self._lock = threading.RLock()

        _LOG.info(
            "KnowledgeEngine initialised",
            extra={"metadata": {"data_dir": str(self._data_dir)}},
        )

    # ------------------------------------------------------------------
    # Core ingestion API
    # ------------------------------------------------------------------

    def create_knowledge(
        self,
        topic: str,
        *,
        hypothesis_ids: tuple[str, ...] = (),
        experiment_ids: tuple[str, ...] = (),
        evidence_ids: tuple[str, ...] = (),
        validation_ids: tuple[str, ...] = (),
        tags: tuple[str, ...] = (),
        initial_confidence: float | None = None,
        confidence_reason: str = "Initial assessment.",
    ) -> KnowledgeObject:
        """Create and register a new :class:`KnowledgeObject`.

        Parameters
        ----------
        topic:
            Short description of the knowledge domain.
        hypothesis_ids / experiment_ids / evidence_ids / validation_ids:
            Pre-linked artefact IDs.
        tags:
            Classification tags.
        initial_confidence:
            If provided, initialise the confidence history with this value.
        confidence_reason:
            Reason for the initial confidence value.

        Returns
        -------
        KnowledgeObject
            The newly created (and registered) object.

        Raises
        ------
        DuplicateKnowledgeError
            Propagated from the registry if the topic produces a collision
            (callers should catch this only if they construct their own IDs).
        """
        with self._lock:
            knowledge = KnowledgeObject(
                topic=topic,
                hypothesis_ids=hypothesis_ids,
                experiment_ids=experiment_ids,
                evidence_ids=evidence_ids,
                validation_ids=validation_ids,
                tags=tags,
            )
            if initial_confidence is not None:
                knowledge = knowledge.update_confidence(
                    initial_confidence, confidence_reason
                )

            # Generate initial recommendations
            recs = generate_recommendations(knowledge)
            knowledge = knowledge.with_recommendations(recs)

            self._registry.register(knowledge)

            # Timeline: research question phase
            self._timeline.append(
                TimelineEvent(
                    knowledge_id=knowledge.knowledge_id,
                    phase=TimelinePhase.RESEARCH_QUESTION,
                    description=f"Knowledge object created for topic: {topic!r}",
                )
            )

            self._emit(EVT_KNOWLEDGE_CREATED, knowledge)
            _LOG.info(
                "Knowledge object created",
                extra={
                    "metadata": {
                        "knowledge_id": knowledge.knowledge_id,
                        "topic": topic,
                    }
                },
            )
            return knowledge

    def update_knowledge(self, knowledge: KnowledgeObject) -> KnowledgeObject:
        """Replace the registered entry with a mutated *knowledge* instance.

        Regenerates recommendations, updates the timeline, and emits
        ``knowledge.updated``.

        Parameters
        ----------
        knowledge:
            The new (mutated) instance to store.

        Returns
        -------
        KnowledgeObject
            The same instance (with recommendations refreshed).

        Raises
        ------
        KnowledgeNotFoundError
            If the knowledge_id has not been registered.
        """
        with self._lock:
            # Regenerate recommendations
            recs = generate_recommendations(knowledge)
            knowledge = knowledge.with_recommendations(recs)

            self._registry.update(knowledge)

            self._timeline.append(
                TimelineEvent(
                    knowledge_id=knowledge.knowledge_id,
                    phase=TimelinePhase.KNOWLEDGE_UPDATE,
                    description=f"Knowledge object updated: {knowledge.knowledge_id!r}",
                )
            )
            self._emit(EVT_KNOWLEDGE_UPDATED, knowledge)
            _LOG.info(
                "Knowledge object updated",
                extra={"metadata": {"knowledge_id": knowledge.knowledge_id}},
            )
            return knowledge

    # ------------------------------------------------------------------
    # Evidence ingestion
    # ------------------------------------------------------------------

    def attach_supporting_evidence(
        self,
        knowledge_id: str,
        evidence_id: str,
        *,
        confidence: float | None = None,
        confidence_reason: str = "Supporting evidence attached.",
    ) -> KnowledgeObject:
        """Attach supporting evidence to a KnowledgeObject.

        Optionally updates confidence when *confidence* is provided.
        """
        with self._lock:
            k = self._registry.get(knowledge_id)
            k = k.add_supporting_evidence(evidence_id)
            if confidence is not None:
                k = k.update_confidence(
                    confidence, confidence_reason, evidence_id=evidence_id
                )
            recs = generate_recommendations(k)
            k = k.with_recommendations(recs)
            self._registry.update(k)
            self._timeline.append(
                TimelineEvent(
                    knowledge_id=knowledge_id,
                    phase=TimelinePhase.EVIDENCE,
                    description=f"Supporting evidence attached: {evidence_id!r}",
                    artifact_id=evidence_id,
                )
            )
            self._emit(EVT_KNOWLEDGE_UPDATED, k)
            return k

    def attach_contradicting_evidence(
        self,
        knowledge_id: str,
        evidence_id: str,
        *,
        confidence: float | None = None,
        confidence_reason: str = "Contradicting evidence attached.",
    ) -> KnowledgeObject:
        """Attach contradicting evidence to a KnowledgeObject."""
        with self._lock:
            k = self._registry.get(knowledge_id)
            k = k.add_contradicting_evidence(evidence_id)
            if confidence is not None:
                k = k.update_confidence(
                    confidence, confidence_reason, evidence_id=evidence_id
                )
            recs = generate_recommendations(k)
            k = k.with_recommendations(recs)
            self._registry.update(k)
            self._timeline.append(
                TimelineEvent(
                    knowledge_id=knowledge_id,
                    phase=TimelinePhase.EVIDENCE,
                    description=f"Contradicting evidence attached: {evidence_id!r}",
                    artifact_id=evidence_id,
                )
            )
            self._emit(EVT_KNOWLEDGE_UPDATED, k)
            return k

    # ------------------------------------------------------------------
    # Graph operations
    # ------------------------------------------------------------------

    def add_relationship(self, relationship: Relationship) -> Relationship:
        """Add *relationship* to the Knowledge Graph.

        Emits ``knowledge.relationship_added``.
        """
        with self._lock:
            self._graph.add_relationship(relationship)
            self._emit(
                EVT_RELATIONSHIP_ADDED,
                relationship,
                extra={
                    "source_id": relationship.source_id,
                    "target_id": relationship.target_id,
                    "relationship_type": relationship.relationship_type.value,
                },
            )
            _LOG.info(
                "Relationship added to graph",
                extra={
                    "metadata": {
                        "relationship_id": relationship.relationship_id,
                        "source_id": relationship.source_id,
                        "target_id": relationship.target_id,
                        "type": relationship.relationship_type.value,
                    }
                },
            )
            return relationship

    # ------------------------------------------------------------------
    # Timeline helpers
    # ------------------------------------------------------------------

    def record_experiment(self, knowledge_id: str, experiment_id: str) -> KnowledgeObject:
        """Link an experiment to a knowledge object and record in the timeline."""
        with self._lock:
            k = self._registry.get(knowledge_id)
            k = k.add_experiment(experiment_id)
            recs = generate_recommendations(k)
            k = k.with_recommendations(recs)
            self._registry.update(k)
            self._timeline.append(
                TimelineEvent(
                    knowledge_id=knowledge_id,
                    phase=TimelinePhase.EXPERIMENT,
                    description=f"Experiment recorded: {experiment_id!r}",
                    artifact_id=experiment_id,
                )
            )
            self._emit(EVT_KNOWLEDGE_UPDATED, k)
            return k

    def record_validation(self, knowledge_id: str, validation_id: str) -> KnowledgeObject:
        """Link a validation to a knowledge object and record in the timeline."""
        with self._lock:
            k = self._registry.get(knowledge_id)
            k = k.add_validation(validation_id)
            recs = generate_recommendations(k)
            k = k.with_recommendations(recs)
            self._registry.update(k)
            self._timeline.append(
                TimelineEvent(
                    knowledge_id=knowledge_id,
                    phase=TimelinePhase.VALIDATION,
                    description=f"Validation recorded: {validation_id!r}",
                    artifact_id=validation_id,
                )
            )
            self._emit(EVT_KNOWLEDGE_UPDATED, k)
            return k

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def search(
        self,
        query: SearchQuery,
        *,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[KnowledgeObject]:
        """Search the knowledge base.  See :func:`~quantlab_knowledge.search.search`."""
        with self._lock:
            all_objects = self._registry.all()
        return search(all_objects, query, graph=self._graph, limit=limit, offset=offset)

    # ------------------------------------------------------------------
    # Retrieval
    # ------------------------------------------------------------------

    def get(self, knowledge_id: str) -> KnowledgeObject:
        """Return the KnowledgeObject for *knowledge_id*.

        Raises
        ------
        KnowledgeNotFoundError
        """
        return self._registry.get(knowledge_id)

    def all(self) -> list[KnowledgeObject]:
        """Return all registered KnowledgeObjects."""
        return self._registry.all()

    @property
    def graph(self) -> KnowledgeGraph:
        """Access the Knowledge Graph."""
        return self._graph

    @property
    def timeline(self) -> ResearchTimeline:
        """Access the Research Timeline."""
        return self._timeline

    @property
    def registry(self) -> KnowledgeRegistry:
        """Access the Knowledge Registry."""
        return self._registry

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------

    def summary(self) -> KnowledgeSummary:
        """Return a point-in-time summary of the engine state."""
        with self._lock:
            return summarise_engine(self._registry.all(), self._graph, self._timeline)

    def summarise_object(self, knowledge_id: str) -> KnowledgeObjectSummary:
        """Return a summary for a single KnowledgeObject."""
        return summarise_knowledge_object(self._registry.get(knowledge_id))

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def save(self) -> None:
        """Persist engine state to :attr:`data_dir`."""
        with self._lock:
            # Registry
            reg_path = self._data_dir / "registry.json"
            reg_data = {k.knowledge_id: k.to_dict() for k in self._registry.all()}
            reg_path.write_text(json.dumps(reg_data, indent=2), encoding="utf-8")

            # Graph
            self._graph.save(self._data_dir / "graph.json")

            # Timeline
            self._timeline.save(self._data_dir / "timeline.json")

        _LOG.info(
            "KnowledgeEngine state saved",
            extra={"metadata": {"data_dir": str(self._data_dir)}},
        )

    def load(self) -> None:
        """Load engine state from :attr:`data_dir` (replaces in-memory state)."""
        with self._lock:
            reg_path = self._data_dir / "registry.json"
            if reg_path.exists():
                raw = json.loads(reg_path.read_text(encoding="utf-8"))
                self._registry.clear()
                for kid, kdict in raw.items():
                    ko = _knowledge_from_dict(kdict)
                    self._registry.upsert(ko)

            graph_path = self._data_dir / "graph.json"
            if graph_path.exists():
                self._graph = KnowledgeGraph.load(graph_path)

            timeline_path = self._data_dir / "timeline.json"
            if timeline_path.exists():
                self._timeline = ResearchTimeline.load(timeline_path)

        _LOG.info(
            "KnowledgeEngine state loaded",
            extra={"metadata": {"data_dir": str(self._data_dir)}},
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _emit(
        self,
        event_type: str,
        payload: Any,
        extra: dict[str, Any] | None = None,
    ) -> None:
        metadata: dict[str, Any] = extra or {}
        event = Event(
            event_type=event_type,
            source=self._source,
            payload=payload,
            metadata=metadata,
        )
        try:
            self._dispatcher.publish(event)
        except Exception as exc:  # pragma: no cover
            _LOG.warning(
                "Event dispatch failed",
                extra={"metadata": {"event_type": event_type, "error": str(exc)}},
            )

    def __repr__(self) -> str:
        return (
            f"KnowledgeEngine("
            f"objects={len(self._registry)}, "
            f"edges={self._graph.edge_count}, "
            f"timeline_events={len(self._timeline)})"
        )


# ---------------------------------------------------------------------------
# Persistence helpers
# ---------------------------------------------------------------------------


def _knowledge_from_dict(data: dict[str, Any]) -> KnowledgeObject:
    """Reconstruct a :class:`KnowledgeObject` from a plain dictionary."""
    from quantlab_knowledge.confidence import ConfidenceEntry

    history_data = data.get("confidence_history", [])
    entries = tuple(
        ConfidenceEntry(
            value=e["value"],
            reason=e["reason"],
            evidence_id=e.get("evidence_id"),
            recorded_at=datetime.fromisoformat(e["recorded_at"]),
        )
        for e in history_data
    )
    confidence_history = ConfidenceHistory(entries=entries)

    return KnowledgeObject(
        knowledge_id=data["knowledge_id"],
        topic=data["topic"],
        hypothesis_ids=tuple(data.get("hypothesis_ids", [])),
        experiment_ids=tuple(data.get("experiment_ids", [])),
        evidence_ids=tuple(data.get("evidence_ids", [])),
        validation_ids=tuple(data.get("validation_ids", [])),
        confidence_history=confidence_history,
        supporting_evidence=tuple(data.get("supporting_evidence", [])),
        contradicting_evidence=tuple(data.get("contradicting_evidence", [])),
        recommendations=tuple(data.get("recommendations", [])),
        tags=tuple(data.get("tags", [])),
        created_at=datetime.fromisoformat(data["created_at"]),
        updated_at=datetime.fromisoformat(data["updated_at"]),
    )

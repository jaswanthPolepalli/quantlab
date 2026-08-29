"""Tests for quantlab_knowledge.knowledge_engine (KnowledgeEngine)."""

from __future__ import annotations

import threading
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from kernel.events import EventDispatcher, Event
from quantlab_knowledge.exceptions import KnowledgeNotFoundError
from quantlab_knowledge.knowledge_engine import (
    EVT_KNOWLEDGE_CREATED,
    EVT_KNOWLEDGE_UPDATED,
    EVT_RELATIONSHIP_ADDED,
    KnowledgeEngine,
    _knowledge_from_dict,
)
from quantlab_knowledge.knowledge import KnowledgeObject
from quantlab_knowledge.relationships import Relationship, RelationshipType
from quantlab_knowledge.search import SearchQuery
from quantlab_knowledge.timeline import TimelinePhase


class TestKnowledgeEngineCreation:
    def test_create_knowledge(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Test Topic")
        assert k.topic == "Test Topic"
        assert k.knowledge_id != ""

    def test_create_knowledge_registered(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Alpha")
        assert engine.get(k.knowledge_id) is not None

    def test_create_with_initial_confidence(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Alpha", initial_confidence=0.7, confidence_reason="test")
        assert k.current_confidence == 0.7

    def test_create_with_all_fields(self, engine: KnowledgeEngine):
        k = engine.create_knowledge(
            "Full",
            hypothesis_ids=("hyp-1",),
            experiment_ids=("exp-1",),
            evidence_ids=("ev-1",),
            validation_ids=("val-1",),
            tags=("sma",),
        )
        assert "hyp-1" in k.hypothesis_ids
        assert "val-1" in k.validation_ids

    def test_create_emits_event(self, tmp_path: Path):
        received: list[Event] = []
        dispatcher = EventDispatcher()
        dispatcher.subscribe(EVT_KNOWLEDGE_CREATED, lambda e: received.append(e))
        eng = KnowledgeEngine(data_dir=tmp_path / "k", dispatcher=dispatcher)
        eng.create_knowledge("Topic")
        assert len(received) == 1
        assert received[0].event_type == EVT_KNOWLEDGE_CREATED

    def test_create_adds_timeline_event(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Timeline Test")
        events = engine.timeline.events_for(k.knowledge_id)
        assert any(e.phase == TimelinePhase.RESEARCH_QUESTION for e in events)

    def test_create_generates_recommendations(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Recs Test")
        assert isinstance(k.recommendations, tuple)


class TestKnowledgeEngineUpdate:
    def test_update_knowledge(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Orig")
        k2 = k.add_tag("new-tag")
        updated = engine.update_knowledge(k2)
        stored = engine.get(k.knowledge_id)
        assert "new-tag" in stored.tags

    def test_update_missing_raises(self, engine: KnowledgeEngine):
        k = KnowledgeObject(topic="Ghost")
        with pytest.raises(KnowledgeNotFoundError):
            engine.update_knowledge(k)

    def test_update_emits_event(self, tmp_path: Path):
        received: list[Event] = []
        dispatcher = EventDispatcher()
        dispatcher.subscribe(EVT_KNOWLEDGE_UPDATED, lambda e: received.append(e))
        eng = KnowledgeEngine(data_dir=tmp_path / "k", dispatcher=dispatcher)
        k = eng.create_knowledge("Upd")
        eng.update_knowledge(k.add_tag("x"))
        assert any(e.event_type == EVT_KNOWLEDGE_UPDATED for e in received)

    def test_update_refreshes_recommendations(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Recs")
        k2 = k.add_supporting_evidence("ev-1")
        updated = engine.update_knowledge(k2)
        assert isinstance(updated.recommendations, tuple)


class TestKnowledgeEngineEvidence:
    def test_attach_supporting(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Evidence Test")
        k2 = engine.attach_supporting_evidence(k.knowledge_id, "ev-001")
        assert "ev-001" in k2.supporting_evidence

    def test_attach_supporting_with_confidence(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("E")
        k2 = engine.attach_supporting_evidence(k.knowledge_id, "ev-001", confidence=0.8)
        assert k2.current_confidence == 0.8

    def test_attach_contradicting(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Contra")
        k2 = engine.attach_contradicting_evidence(k.knowledge_id, "ev-bad")
        assert "ev-bad" in k2.contradicting_evidence
        assert k2.has_contradictions is True

    def test_attach_contradicting_with_confidence(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("C")
        k2 = engine.attach_contradicting_evidence(k.knowledge_id, "ev-bad", confidence=0.2)
        assert k2.current_confidence == 0.2

    def test_attach_adds_timeline(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("TL")
        engine.attach_supporting_evidence(k.knowledge_id, "ev-1")
        events = engine.timeline.events_for(k.knowledge_id)
        phases = [e.phase for e in events]
        assert TimelinePhase.EVIDENCE in phases


class TestKnowledgeEngineTimeline:
    def test_record_experiment(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Exp")
        k2 = engine.record_experiment(k.knowledge_id, "exp-001")
        assert "exp-001" in k2.experiment_ids
        phases = engine.timeline.phases_for(k.knowledge_id)
        assert TimelinePhase.EXPERIMENT in phases

    def test_record_validation(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Val")
        k2 = engine.record_validation(k.knowledge_id, "val-001")
        assert "val-001" in k2.validation_ids
        phases = engine.timeline.phases_for(k.knowledge_id)
        assert TimelinePhase.VALIDATION in phases


class TestKnowledgeEngineGraph:
    def test_add_relationship(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Graph Test")
        rel = Relationship(
            source_id=k.knowledge_id,
            target_id="ev-001",
            relationship_type=RelationshipType.SUPPORTS,
        )
        engine.add_relationship(rel)
        assert engine.graph.edge_count == 1

    def test_add_relationship_emits_event(self, tmp_path: Path):
        received: list[Event] = []
        dispatcher = EventDispatcher()
        dispatcher.subscribe(EVT_RELATIONSHIP_ADDED, lambda e: received.append(e))
        eng = KnowledgeEngine(data_dir=tmp_path / "k", dispatcher=dispatcher)
        k = eng.create_knowledge("G")
        rel = Relationship(
            source_id=k.knowledge_id,
            target_id="ev-1",
            relationship_type=RelationshipType.SUPPORTS,
        )
        eng.add_relationship(rel)
        assert len(received) == 1
        assert received[0].event_type == EVT_RELATIONSHIP_ADDED


class TestKnowledgeEngineSearch:
    def test_search_by_topic(self, engine: KnowledgeEngine):
        engine.create_knowledge("SMA Crossover")
        engine.create_knowledge("RSI Divergence")
        results = engine.search(SearchQuery(topic="sma"))
        assert len(results) == 1

    def test_search_empty_query_returns_all(self, engine: KnowledgeEngine):
        engine.create_knowledge("A")
        engine.create_knowledge("B")
        assert len(engine.search(SearchQuery())) == 2

    def test_search_with_limit(self, engine: KnowledgeEngine):
        for i in range(5):
            engine.create_knowledge(f"Topic {i}")
        assert len(engine.search(SearchQuery(), limit=3)) == 3


class TestKnowledgeEngineSummary:
    def test_summary(self, engine: KnowledgeEngine):
        engine.create_knowledge("A")
        engine.create_knowledge("B")
        s = engine.summary()
        assert s.total_knowledge_objects == 2

    def test_summarise_object(self, engine: KnowledgeEngine):
        k = engine.create_knowledge("Single")
        s = engine.summarise_object(k.knowledge_id)
        assert s.topic == "Single"


class TestKnowledgeEngineAll:
    def test_all_returns_all(self, engine: KnowledgeEngine):
        engine.create_knowledge("X")
        engine.create_knowledge("Y")
        all_k = engine.all()
        assert len(all_k) == 2


class TestKnowledgeEngineAccessors:
    def test_graph_accessor(self, engine: KnowledgeEngine):
        from quantlab_knowledge.graph import KnowledgeGraph
        assert isinstance(engine.graph, KnowledgeGraph)

    def test_timeline_accessor(self, engine: KnowledgeEngine):
        from quantlab_knowledge.timeline import ResearchTimeline
        assert isinstance(engine.timeline, ResearchTimeline)

    def test_registry_accessor(self, engine: KnowledgeEngine):
        from quantlab_knowledge.registry import KnowledgeRegistry
        assert isinstance(engine.registry, KnowledgeRegistry)

    def test_repr(self, engine: KnowledgeEngine):
        assert "KnowledgeEngine" in repr(engine)


class TestKnowledgeEnginePersistence:
    def test_save_and_load(self, tmp_path: Path):
        eng = KnowledgeEngine(data_dir=tmp_path / "k")
        k = eng.create_knowledge("Persisted Topic", initial_confidence=0.7, confidence_reason="init")
        eng.attach_supporting_evidence(k.knowledge_id, "ev-001")
        rel = Relationship(
            source_id=k.knowledge_id,
            target_id="ev-001",
            relationship_type=RelationshipType.SUPPORTS,
        )
        eng.add_relationship(rel)
        eng.save()

        eng2 = KnowledgeEngine(data_dir=tmp_path / "k")
        eng2.load()
        k2 = eng2.get(k.knowledge_id)
        assert k2.topic == "Persisted Topic"
        assert k2.current_confidence == 0.7
        assert "ev-001" in k2.supporting_evidence
        assert eng2.graph.edge_count == 1

    def test_load_empty_dir(self, tmp_path: Path):
        eng = KnowledgeEngine(data_dir=tmp_path / "empty")
        eng.load()  # should not raise
        assert len(eng.all()) == 0


class TestKnowledgeFromDict:
    def test_round_trip(self, engine: KnowledgeEngine):
        k = engine.create_knowledge(
            "Round Trip",
            initial_confidence=0.6,
            confidence_reason="init",
        )
        d = k.to_dict()
        k2 = _knowledge_from_dict(d)
        assert k2.knowledge_id == k.knowledge_id
        assert k2.topic == k.topic
        assert k2.current_confidence == pytest.approx(0.6, abs=1e-6)


class TestKnowledgeEngineThreadSafety:
    def test_concurrent_create(self, tmp_path: Path):
        eng = KnowledgeEngine(data_dir=tmp_path / "ts")
        errors: list[Exception] = []

        def create_n(n: int) -> None:
            for i in range(n):
                try:
                    eng.create_knowledge(f"Topic-{threading.current_thread().name}-{i}")
                except Exception as e:
                    errors.append(e)

        threads = [threading.Thread(target=create_n, args=(10,)) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert errors == []
        assert len(eng.all()) == 50

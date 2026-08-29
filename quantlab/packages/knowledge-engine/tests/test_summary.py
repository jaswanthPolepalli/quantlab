"""Tests for quantlab_knowledge.summary."""

from __future__ import annotations

import pytest

from quantlab_knowledge.graph import KnowledgeGraph
from quantlab_knowledge.knowledge import KnowledgeObject
from quantlab_knowledge.relationships import Relationship, RelationshipType
from quantlab_knowledge.summary import (
    KnowledgeObjectSummary,
    KnowledgeSummary,
    summarise_engine,
    summarise_knowledge_object,
)
from quantlab_knowledge.timeline import ResearchTimeline, TimelineEvent, TimelinePhase


def make_k(topic: str = "Test") -> KnowledgeObject:
    return KnowledgeObject(topic=topic)


class TestKnowledgeObjectSummary:
    def test_basic_summary(self):
        k = make_k("Alpha")
        s = summarise_knowledge_object(k)
        assert s.topic == "Alpha"
        assert s.current_confidence == 0.0
        assert s.has_contradictions is False

    def test_summary_with_evidence(self):
        k = make_k()
        k = k.add_supporting_evidence("ev-1")
        k = k.add_contradicting_evidence("ev-bad")
        k = k.update_confidence(0.5, "review")
        s = summarise_knowledge_object(k)
        assert s.supporting_count == 1
        assert s.contradicting_count == 1
        assert s.has_contradictions is True
        assert s.confidence_entries == 1

    def test_to_dict_keys(self):
        s = summarise_knowledge_object(make_k())
        d = s.to_dict()
        assert "knowledge_id" in d
        assert "topic" in d
        assert "current_confidence" in d

    def test_tags_counted(self):
        k = make_k().add_tag("sma").add_tag("alpha")
        s = summarise_knowledge_object(k)
        assert s.tag_count == 2


class TestKnowledgeSummary:
    def test_empty_engine_summary(self):
        g = KnowledgeGraph()
        tl = ResearchTimeline()
        s = summarise_engine([], g, tl)
        assert s.total_knowledge_objects == 0
        assert s.average_confidence == 0.0

    def test_summary_with_objects(self):
        k1 = make_k("A").update_confidence(0.8, "good")
        k2 = make_k("B").update_confidence(0.4, "low")
        g = KnowledgeGraph()
        g.add_relationship(
            Relationship(
                source_id=k1.knowledge_id,
                target_id="ev-1",
                relationship_type=RelationshipType.SUPPORTS,
            )
        )
        tl = ResearchTimeline()
        tl.append(TimelineEvent(
            knowledge_id=k1.knowledge_id,
            phase=TimelinePhase.RESEARCH_QUESTION,
            description="test",
        ))
        s = summarise_engine([k1, k2], g, tl)
        assert s.total_knowledge_objects == 2
        assert s.total_relationships == 1
        assert s.total_timeline_events == 1
        assert abs(s.average_confidence - 0.6) < 0.01

    def test_contradictions_counted(self):
        k = make_k().add_contradicting_evidence("ev-bad")
        g = KnowledgeGraph()
        tl = ResearchTimeline()
        s = summarise_engine([k], g, tl)
        assert s.knowledge_with_contradictions == 1

    def test_recommendations_counted(self):
        k = make_k().with_recommendations(("Do X.",))
        g = KnowledgeGraph()
        tl = ResearchTimeline()
        s = summarise_engine([k], g, tl)
        assert s.knowledge_with_recommendations == 1

    def test_top_topics(self):
        ks = [make_k(f"Topic {i}") for i in range(15)]
        g = KnowledgeGraph()
        tl = ResearchTimeline()
        s = summarise_engine(ks, g, tl)
        assert len(s.top_topics) <= 10

    def test_to_dict(self):
        g = KnowledgeGraph()
        tl = ResearchTimeline()
        s = summarise_engine([], g, tl)
        d = s.to_dict()
        assert "total_knowledge_objects" in d
        assert "average_confidence" in d

    def test_repr(self):
        g = KnowledgeGraph()
        tl = ResearchTimeline()
        s = summarise_engine([], g, tl)
        assert "KnowledgeSummary" in repr(s)

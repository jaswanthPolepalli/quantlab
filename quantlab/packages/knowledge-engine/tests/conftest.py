"""
Shared test fixtures for the quantlab-knowledge-engine test suite.
"""

from __future__ import annotations

import pytest
from pathlib import Path

from quantlab_knowledge.knowledge import KnowledgeObject
from quantlab_knowledge.confidence import ConfidenceHistory
from quantlab_knowledge.knowledge_engine import KnowledgeEngine
from quantlab_knowledge.graph import KnowledgeGraph
from quantlab_knowledge.timeline import ResearchTimeline
from quantlab_knowledge.relationships import Relationship, RelationshipType


@pytest.fixture()
def empty_knowledge() -> KnowledgeObject:
    """A bare KnowledgeObject with no linked artefacts."""
    return KnowledgeObject(topic="Test Topic")


@pytest.fixture()
def rich_knowledge() -> KnowledgeObject:
    """A KnowledgeObject pre-loaded with evidence and confidence history."""
    k = KnowledgeObject(
        topic="SMA Crossover Alpha",
        hypothesis_ids=("hyp-001",),
        experiment_ids=("exp-001",),
        evidence_ids=("ev-001", "ev-002", "ev-003"),
        validation_ids=("val-001",),
        tags=("sma", "alpha"),
    )
    k = k.update_confidence(0.7, "Initial evidence review.", evidence_id="ev-001")
    k = k.add_supporting_evidence("ev-001")
    k = k.add_supporting_evidence("ev-002")
    return k


@pytest.fixture()
def knowledge_graph() -> KnowledgeGraph:
    return KnowledgeGraph(name="test-graph")


@pytest.fixture()
def research_timeline() -> ResearchTimeline:
    return ResearchTimeline()


@pytest.fixture()
def engine(tmp_path: Path) -> KnowledgeEngine:
    """A fresh KnowledgeEngine backed by a temporary directory."""
    return KnowledgeEngine(data_dir=tmp_path / "knowledge")


@pytest.fixture()
def sample_relationship(rich_knowledge: KnowledgeObject) -> Relationship:
    return Relationship(
        source_id=rich_knowledge.knowledge_id,
        target_id="ev-001",
        relationship_type=RelationshipType.SUPPORTS,
        confidence=0.9,
        notes="Strong correlation.",
    )

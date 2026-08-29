"""
quantlab_knowledge
==================
QuantLab Knowledge Engine – public API.

The Knowledge Engine transforms research artifacts (hypotheses, experiments,
evidence, validation results) into institutional knowledge with confidence
tracking, relationship graphs, chronological timelines, and deterministic
recommendations.

Quick start
-----------
::

    from quantlab_knowledge import KnowledgeEngine, SearchQuery
    from pathlib import Path

    engine = KnowledgeEngine(data_dir=Path("/tmp/knowledge"))
    k = engine.create_knowledge(
        "SMA Crossover Alpha",
        initial_confidence=0.6,
        confidence_reason="Initial hypothesis.",
    )
    print(k.current_confidence)
"""

from __future__ import annotations

from quantlab_knowledge.confidence import ConfidenceEntry, ConfidenceHistory
from quantlab_knowledge.exceptions import (
    ConfidenceError,
    DuplicateKnowledgeError,
    GraphError,
    KnowledgeEngineException,
    KnowledgeNotFoundError,
    RecommendationError,
    RelationshipError,
    SearchError,
    TimelineError,
)
from quantlab_knowledge.graph import KnowledgeGraph
from quantlab_knowledge.knowledge import KnowledgeObject
from quantlab_knowledge.knowledge_engine import (
    EVT_KNOWLEDGE_CREATED,
    EVT_KNOWLEDGE_UPDATED,
    EVT_RELATIONSHIP_ADDED,
    KnowledgeEngine,
)
from quantlab_knowledge.recommendations import (
    DEFAULT_RULES,
    CONFIDENCE_HIGH_THRESHOLD,
    CONFIDENCE_LOW_THRESHOLD,
    MIN_EVIDENCE_COUNT,
    MIN_EXPERIMENT_COUNT,
    MIN_VALIDATION_COUNT,
    REC_CONTRADICTORY_EVIDENCE,
    REC_HIGH_CONFIDENCE_STABLE,
    REC_INCREASE_SAMPLE_SIZE,
    REC_LOW_CONFIDENCE,
    REC_MORE_VALIDATION_REQUIRED,
    REC_NO_EVIDENCE,
    REC_NO_EXPERIMENTS,
    REC_NO_VALIDATION,
    REC_REPEAT_LARGER_DATASET,
    REC_RUN_BEARISH_REGIME,
    RecommendationRule,
    generate_recommendations,
)
from quantlab_knowledge.registry import KnowledgeRegistry
from quantlab_knowledge.relationships import Relationship, RelationshipType
from quantlab_knowledge.search import SearchQuery, search
from quantlab_knowledge.summary import (
    KnowledgeObjectSummary,
    KnowledgeSummary,
    summarise_engine,
    summarise_knowledge_object,
)
from quantlab_knowledge.timeline import (
    ResearchTimeline,
    TimelineEvent,
    TimelinePhase,
)
from quantlab_knowledge.version import __version__, __version_info__

__all__ = [
    # Version
    "__version__",
    "__version_info__",
    # Engine
    "KnowledgeEngine",
    "EVT_KNOWLEDGE_CREATED",
    "EVT_KNOWLEDGE_UPDATED",
    "EVT_RELATIONSHIP_ADDED",
    # Core models
    "KnowledgeObject",
    "KnowledgeRegistry",
    # Confidence
    "ConfidenceEntry",
    "ConfidenceHistory",
    # Graph
    "KnowledgeGraph",
    "Relationship",
    "RelationshipType",
    # Timeline
    "ResearchTimeline",
    "TimelineEvent",
    "TimelinePhase",
    # Recommendations
    "RecommendationRule",
    "DEFAULT_RULES",
    "generate_recommendations",
    "CONFIDENCE_HIGH_THRESHOLD",
    "CONFIDENCE_LOW_THRESHOLD",
    "MIN_EVIDENCE_COUNT",
    "MIN_EXPERIMENT_COUNT",
    "MIN_VALIDATION_COUNT",
    "REC_CONTRADICTORY_EVIDENCE",
    "REC_HIGH_CONFIDENCE_STABLE",
    "REC_INCREASE_SAMPLE_SIZE",
    "REC_LOW_CONFIDENCE",
    "REC_MORE_VALIDATION_REQUIRED",
    "REC_NO_EVIDENCE",
    "REC_NO_EXPERIMENTS",
    "REC_NO_VALIDATION",
    "REC_REPEAT_LARGER_DATASET",
    "REC_RUN_BEARISH_REGIME",
    # Search
    "SearchQuery",
    "search",
    # Summary
    "KnowledgeSummary",
    "KnowledgeObjectSummary",
    "summarise_engine",
    "summarise_knowledge_object",
    # Exceptions
    "KnowledgeEngineException",
    "KnowledgeNotFoundError",
    "DuplicateKnowledgeError",
    "RelationshipError",
    "ConfidenceError",
    "TimelineError",
    "SearchError",
    "RecommendationError",
    "GraphError",
]

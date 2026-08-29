"""Tests verifying the public API surface of quantlab_knowledge."""

from __future__ import annotations

import pytest


class TestPublicImports:
    """All symbols listed in __all__ must be importable from the package root."""

    def test_version(self):
        from quantlab_knowledge import __version__, __version_info__
        assert __version__ == "1.0.0"
        assert __version_info__ == (1, 0, 0)

    def test_engine_importable(self):
        from quantlab_knowledge import KnowledgeEngine
        assert KnowledgeEngine is not None

    def test_event_type_constants(self):
        from quantlab_knowledge import (
            EVT_KNOWLEDGE_CREATED,
            EVT_KNOWLEDGE_UPDATED,
            EVT_RELATIONSHIP_ADDED,
        )
        assert EVT_KNOWLEDGE_CREATED == "knowledge.created"
        assert EVT_KNOWLEDGE_UPDATED == "knowledge.updated"
        assert EVT_RELATIONSHIP_ADDED == "knowledge.relationship_added"

    def test_core_models_importable(self):
        from quantlab_knowledge import KnowledgeObject, KnowledgeRegistry
        assert KnowledgeObject is not None
        assert KnowledgeRegistry is not None

    def test_confidence_importable(self):
        from quantlab_knowledge import ConfidenceEntry, ConfidenceHistory
        assert ConfidenceEntry is not None
        assert ConfidenceHistory is not None

    def test_graph_importable(self):
        from quantlab_knowledge import KnowledgeGraph, Relationship, RelationshipType
        assert KnowledgeGraph is not None
        assert RelationshipType is not None

    def test_timeline_importable(self):
        from quantlab_knowledge import ResearchTimeline, TimelineEvent, TimelinePhase
        assert ResearchTimeline is not None
        assert TimelinePhase is not None

    def test_recommendations_importable(self):
        from quantlab_knowledge import (
            generate_recommendations,
            DEFAULT_RULES,
            RecommendationRule,
        )
        assert generate_recommendations is not None
        assert isinstance(DEFAULT_RULES, list)

    def test_rec_constants_importable(self):
        from quantlab_knowledge import (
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
        )
        assert isinstance(REC_CONTRADICTORY_EVIDENCE, str)

    def test_search_importable(self):
        from quantlab_knowledge import SearchQuery, search
        assert SearchQuery is not None
        assert search is not None

    def test_summary_importable(self):
        from quantlab_knowledge import (
            KnowledgeSummary,
            KnowledgeObjectSummary,
            summarise_engine,
            summarise_knowledge_object,
        )
        assert KnowledgeSummary is not None

    def test_all_exceptions_importable(self):
        from quantlab_knowledge import (
            KnowledgeEngineException,
            KnowledgeNotFoundError,
            DuplicateKnowledgeError,
            RelationshipError,
            ConfidenceError,
            TimelineError,
            SearchError,
            RecommendationError,
            GraphError,
        )
        assert issubclass(KnowledgeNotFoundError, KnowledgeEngineException)

    def test_thresholds_importable(self):
        from quantlab_knowledge import (
            CONFIDENCE_HIGH_THRESHOLD,
            CONFIDENCE_LOW_THRESHOLD,
            MIN_EVIDENCE_COUNT,
            MIN_EXPERIMENT_COUNT,
            MIN_VALIDATION_COUNT,
        )
        assert 0.0 < CONFIDENCE_LOW_THRESHOLD < CONFIDENCE_HIGH_THRESHOLD <= 1.0

    def test_all_symbols_in_dunder_all(self):
        import quantlab_knowledge
        for name in quantlab_knowledge.__all__:
            assert hasattr(quantlab_knowledge, name), f"Missing: {name}"

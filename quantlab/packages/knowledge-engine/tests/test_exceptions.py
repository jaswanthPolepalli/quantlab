"""Tests for quantlab_knowledge.exceptions."""

from __future__ import annotations

import pytest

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


class TestExceptionHierarchy:
    def test_knowledge_not_found_is_engine_exception(self):
        exc = KnowledgeNotFoundError("kid-001")
        assert isinstance(exc, KnowledgeEngineException)

    def test_duplicate_knowledge_is_engine_exception(self):
        exc = DuplicateKnowledgeError("kid-001")
        assert isinstance(exc, KnowledgeEngineException)

    def test_relationship_error_is_engine_exception(self):
        exc = RelationshipError("bad")
        assert isinstance(exc, KnowledgeEngineException)

    def test_confidence_error_is_engine_exception(self):
        exc = ConfidenceError("bad")
        assert isinstance(exc, KnowledgeEngineException)

    def test_timeline_error_is_engine_exception(self):
        exc = TimelineError("bad")
        assert isinstance(exc, KnowledgeEngineException)

    def test_search_error_is_engine_exception(self):
        exc = SearchError("bad")
        assert isinstance(exc, KnowledgeEngineException)

    def test_recommendation_error_is_engine_exception(self):
        exc = RecommendationError("bad")
        assert isinstance(exc, KnowledgeEngineException)

    def test_graph_error_is_engine_exception(self):
        exc = GraphError("bad")
        assert isinstance(exc, KnowledgeEngineException)


class TestKnowledgeNotFoundError:
    def test_message_contains_id(self):
        exc = KnowledgeNotFoundError("kid-999")
        assert "kid-999" in str(exc)

    def test_knowledge_id_attribute(self):
        exc = KnowledgeNotFoundError("kid-abc")
        assert exc.knowledge_id == "kid-abc"


class TestDuplicateKnowledgeError:
    def test_message_contains_id(self):
        exc = DuplicateKnowledgeError("kid-999")
        assert "kid-999" in str(exc)

    def test_knowledge_id_attribute(self):
        exc = DuplicateKnowledgeError("kid-abc")
        assert exc.knowledge_id == "kid-abc"


class TestAllExceptionsRaiseable:
    @pytest.mark.parametrize(
        "exc_class,args",
        [
            (KnowledgeEngineException, ("msg",)),
            (KnowledgeNotFoundError, ("id",)),
            (DuplicateKnowledgeError, ("id",)),
            (RelationshipError, ("msg",)),
            (ConfidenceError, ("msg",)),
            (TimelineError, ("msg",)),
            (SearchError, ("msg",)),
            (RecommendationError, ("msg",)),
            (GraphError, ("msg",)),
        ],
    )
    def test_can_raise(self, exc_class, args):
        with pytest.raises(exc_class):
            raise exc_class(*args)

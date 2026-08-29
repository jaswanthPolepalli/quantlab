"""
quantlab_knowledge.exceptions
==============================
Domain exceptions for the QuantLab Knowledge Engine.
"""

from __future__ import annotations


class KnowledgeEngineException(Exception):
    """Base class for all Knowledge Engine exceptions."""


class KnowledgeNotFoundError(KnowledgeEngineException):
    """Raised when a KnowledgeObject cannot be located by its ID."""

    def __init__(self, knowledge_id: str) -> None:
        self.knowledge_id = knowledge_id
        super().__init__(f"KnowledgeObject not found: {knowledge_id!r}")


class DuplicateKnowledgeError(KnowledgeEngineException):
    """Raised when attempting to register a KnowledgeObject that already exists."""

    def __init__(self, knowledge_id: str) -> None:
        self.knowledge_id = knowledge_id
        super().__init__(f"KnowledgeObject already registered: {knowledge_id!r}")


class RelationshipError(KnowledgeEngineException):
    """Raised for invalid relationship operations."""


class ConfidenceError(KnowledgeEngineException):
    """Raised when confidence value or history operation is invalid."""


class TimelineError(KnowledgeEngineException):
    """Raised for invalid timeline operations."""


class SearchError(KnowledgeEngineException):
    """Raised when a search query is malformed."""


class RecommendationError(KnowledgeEngineException):
    """Raised when a recommendation cannot be generated."""


class GraphError(KnowledgeEngineException):
    """Raised for invalid graph operations."""

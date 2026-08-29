"""
Tests for quantlab_evidence public API (__init__.py exports).
"""

from __future__ import annotations

import pytest


class TestPublicAPIExports:
    """Verify every symbol in __all__ is importable."""

    def test_evidence_importable(self):
        from quantlab_evidence import Evidence
        assert Evidence is not None

    def test_evidence_store_importable(self):
        from quantlab_evidence import EvidenceStore
        assert EvidenceStore is not None

    def test_evidence_registry_importable(self):
        from quantlab_evidence import EvidenceRegistry
        assert EvidenceRegistry is not None

    def test_evidence_relationship_importable(self):
        from quantlab_evidence import EvidenceRelationship
        assert EvidenceRelationship is not None

    def test_relationship_type_importable(self):
        from quantlab_evidence import RelationshipType
        assert RelationshipType is not None

    def test_evidence_query_importable(self):
        from quantlab_evidence import EvidenceQuery
        assert EvidenceQuery is not None

    def test_matches_importable(self):
        from quantlab_evidence import matches
        assert callable(matches)

    def test_search_engine_importable(self):
        from quantlab_evidence import EvidenceSearchEngine
        assert EvidenceSearchEngine is not None

    def test_environment_snapshot_importable(self):
        from quantlab_evidence import EnvironmentSnapshot
        assert EnvironmentSnapshot is not None

    def test_summary_classes_importable(self):
        from quantlab_evidence import EvidenceStoreSummary, generate_store_summary
        assert EvidenceStoreSummary is not None
        assert callable(generate_store_summary)

    def test_all_exceptions_importable(self):
        from quantlab_evidence import (
            EvidenceAlreadyExistsException,
            EvidenceChecksumException,
            EvidenceImmutabilityException,
            EvidenceNotFoundException,
            EvidenceRelationshipException,
            EvidenceSearchException,
            EvidenceStoreException,
            EvidenceValidationException,
        )
        for exc_cls in [
            EvidenceStoreException,
            EvidenceNotFoundException,
            EvidenceAlreadyExistsException,
            EvidenceImmutabilityException,
            EvidenceChecksumException,
            EvidenceValidationException,
            EvidenceRelationshipException,
            EvidenceSearchException,
        ]:
            assert issubclass(exc_cls, Exception)

    def test_version_importable(self):
        from quantlab_evidence import __version__, __version_info__
        assert isinstance(__version__, str)
        assert isinstance(__version_info__, tuple)
        assert len(__version_info__) == 3

    def test_all_exports_accessible(self):
        import quantlab_evidence
        for name in quantlab_evidence.__all__:
            assert hasattr(quantlab_evidence, name), f"Missing export: {name}"

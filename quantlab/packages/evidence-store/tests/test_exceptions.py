"""
Tests for quantlab_evidence.exceptions.
"""

from __future__ import annotations

import pytest

from quantlab_evidence.exceptions import (
    EvidenceAlreadyExistsException,
    EvidenceChecksumException,
    EvidenceImmutabilityException,
    EvidenceNotFoundException,
    EvidenceRelationshipException,
    EvidenceSearchException,
    EvidenceStoreException,
    EvidenceValidationException,
)


class TestExceptionHierarchy:
    def test_base_exception(self):
        ex = EvidenceStoreException("boom")
        assert str(ex) == "boom"
        assert ex.evidence_id is None
        assert isinstance(ex, Exception)

    def test_base_with_evidence_id(self):
        ex = EvidenceStoreException("boom", evidence_id="eid-1")
        assert ex.evidence_id == "eid-1"

    def test_not_found(self):
        ex = EvidenceNotFoundException("eid-42")
        assert "eid-42" in str(ex)
        assert ex.evidence_id == "eid-42"
        assert isinstance(ex, EvidenceStoreException)

    def test_already_exists(self):
        ex = EvidenceAlreadyExistsException("eid-42")
        assert "eid-42" in str(ex)
        assert ex.evidence_id == "eid-42"

    def test_immutability_without_detail(self):
        ex = EvidenceImmutabilityException("eid-1")
        assert "eid-1" in str(ex)
        assert ex.evidence_id == "eid-1"

    def test_immutability_with_detail(self):
        ex = EvidenceImmutabilityException("eid-1", "Cannot change status.")
        assert "Cannot change status." in str(ex)

    def test_checksum(self):
        ex = EvidenceChecksumException("eid-1", "expected", "actual")
        assert "eid-1" in str(ex)
        assert ex.expected == "expected"
        assert ex.actual == "actual"

    def test_validation(self):
        ex = EvidenceValidationException("bad field")
        assert "bad field" in str(ex)

    def test_relationship(self):
        ex = EvidenceRelationshipException("bad rel")
        assert "bad rel" in str(ex)

    def test_search(self):
        ex = EvidenceSearchException("bad query")
        assert "bad query" in str(ex)

    def test_repr(self):
        ex = EvidenceNotFoundException("eid-99")
        r = repr(ex)
        assert "EvidenceNotFoundException" in r

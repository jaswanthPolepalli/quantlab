"""
Tests for quantlab_evidence.relationships.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from quantlab_evidence.relationships import EvidenceRelationship, RelationshipType


class TestRelationshipType:
    def test_all_types_defined(self):
        types = {rt.value for rt in RelationshipType}
        assert types == {"supports", "contradicts", "extends", "duplicates", "derived_from"}

    def test_str_enum_values(self):
        assert RelationshipType.SUPPORTS == "supports"
        assert RelationshipType.DERIVED_FROM == "derived_from"


class TestEvidenceRelationship:
    def test_minimal_valid(self):
        rel = EvidenceRelationship(
            from_evidence_id="a",
            to_evidence_id="b",
            relationship_type=RelationshipType.SUPPORTS,
        )
        assert rel.from_evidence_id == "a"
        assert rel.to_evidence_id == "b"
        assert rel.notes == ""

    def test_with_notes_and_metadata(self):
        rel = EvidenceRelationship(
            from_evidence_id="a",
            to_evidence_id="b",
            relationship_type=RelationshipType.EXTENDS,
            notes="extends prior work",
            metadata={"confidence": 0.9},
        )
        assert rel.notes == "extends prior work"
        assert rel.metadata["confidence"] == 0.9

    def test_self_referential_rejected(self):
        with pytest.raises(ValidationError):
            EvidenceRelationship(
                from_evidence_id="same",
                to_evidence_id="same",
                relationship_type=RelationshipType.SUPPORTS,
            )

    def test_frozen(self):
        rel = EvidenceRelationship(
            from_evidence_id="a",
            to_evidence_id="b",
            relationship_type=RelationshipType.DUPLICATES,
        )
        with pytest.raises(Exception):
            rel.notes = "mutated"  # type: ignore[misc]

    def test_to_dict(self):
        rel = EvidenceRelationship(
            from_evidence_id="a",
            to_evidence_id="b",
            relationship_type=RelationshipType.CONTRADICTS,
            notes="opposing results",
        )
        d = rel.to_dict()
        assert d["from_evidence_id"] == "a"
        assert d["to_evidence_id"] == "b"
        assert d["relationship_type"] == "contradicts"
        assert d["notes"] == "opposing results"

    def test_from_dict_roundtrip(self):
        rel = EvidenceRelationship(
            from_evidence_id="x",
            to_evidence_id="y",
            relationship_type=RelationshipType.DERIVED_FROM,
            notes="derived",
            metadata={"step": 2},
        )
        restored = EvidenceRelationship.from_dict(rel.to_dict())
        assert restored.from_evidence_id == rel.from_evidence_id
        assert restored.to_evidence_id == rel.to_evidence_id
        assert restored.relationship_type == RelationshipType.DERIVED_FROM
        assert restored.notes == "derived"
        assert restored.metadata == {"step": 2}

    def test_repr(self):
        rel = EvidenceRelationship(
            from_evidence_id="a",
            to_evidence_id="b",
            relationship_type=RelationshipType.SUPPORTS,
        )
        r = repr(rel)
        assert "EvidenceRelationship" in r
        assert "supports" in r

    def test_all_relationship_types_constructible(self):
        for rt in RelationshipType:
            rel = EvidenceRelationship(
                from_evidence_id="a",
                to_evidence_id="b",
                relationship_type=rt,
            )
            assert rel.relationship_type == rt

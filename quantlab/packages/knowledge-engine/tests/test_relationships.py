"""Tests for quantlab_knowledge.relationships."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from quantlab_knowledge.exceptions import RelationshipError
from quantlab_knowledge.relationships import Relationship, RelationshipType


class TestRelationshipType:
    def test_all_types_exist(self):
        types = {rt.value for rt in RelationshipType}
        assert "supports" in types
        assert "contradicts" in types
        assert "extends" in types
        assert "duplicates" in types
        assert "derived_from" in types

    def test_str_enum(self):
        assert str(RelationshipType.SUPPORTS) == "supports"


class TestRelationship:
    def test_valid_relationship(self):
        rel = Relationship(
            source_id="src-1",
            target_id="tgt-1",
            relationship_type=RelationshipType.SUPPORTS,
        )
        assert rel.source_id == "src-1"
        assert rel.target_id == "tgt-1"
        assert rel.relationship_type == RelationshipType.SUPPORTS

    def test_default_confidence_is_one(self):
        rel = Relationship(
            source_id="a",
            target_id="b",
            relationship_type=RelationshipType.CONTRADICTS,
        )
        assert rel.confidence == 1.0

    def test_custom_confidence(self):
        rel = Relationship(
            source_id="a",
            target_id="b",
            relationship_type=RelationshipType.EXTENDS,
            confidence=0.75,
        )
        assert rel.confidence == 0.75

    def test_self_loop_rejected(self):
        with pytest.raises(RelationshipError):
            Relationship(
                source_id="same",
                target_id="same",
                relationship_type=RelationshipType.SUPPORTS,
            )

    def test_immutable(self):
        rel = Relationship(
            source_id="a",
            target_id="b",
            relationship_type=RelationshipType.SUPPORTS,
        )
        with pytest.raises(Exception):
            rel.source_id = "c"  # type: ignore[misc]

    def test_invalid_confidence_low(self):
        with pytest.raises(Exception):
            Relationship(
                source_id="a",
                target_id="b",
                relationship_type=RelationshipType.SUPPORTS,
                confidence=-0.1,
            )

    def test_invalid_confidence_high(self):
        with pytest.raises(Exception):
            Relationship(
                source_id="a",
                target_id="b",
                relationship_type=RelationshipType.SUPPORTS,
                confidence=1.1,
            )

    def test_naive_timestamp_rejected(self):
        with pytest.raises(Exception):
            Relationship(
                source_id="a",
                target_id="b",
                relationship_type=RelationshipType.SUPPORTS,
                created_at=datetime(2024, 1, 1),
            )

    def test_notes_optional(self):
        rel = Relationship(
            source_id="a",
            target_id="b",
            relationship_type=RelationshipType.DUPLICATES,
            notes="Same experiment.",
        )
        assert rel.notes == "Same experiment."

    def test_to_dict(self):
        rel = Relationship(
            source_id="a",
            target_id="b",
            relationship_type=RelationshipType.DERIVED_FROM,
        )
        d = rel.to_dict()
        assert d["source_id"] == "a"
        assert d["target_id"] == "b"
        assert d["relationship_type"] == "derived_from"
        assert "relationship_id" in d
        assert "created_at" in d

    def test_repr(self):
        rel = Relationship(
            source_id="src",
            target_id="tgt",
            relationship_type=RelationshipType.SUPPORTS,
        )
        r = repr(rel)
        assert "supports" in r
        assert "src" in r
        assert "tgt" in r

    def test_unique_ids(self):
        r1 = Relationship(source_id="a", target_id="b", relationship_type=RelationshipType.SUPPORTS)
        r2 = Relationship(source_id="a", target_id="b", relationship_type=RelationshipType.SUPPORTS)
        assert r1.relationship_id != r2.relationship_id

    @pytest.mark.parametrize("rel_type", list(RelationshipType))
    def test_all_types_usable(self, rel_type):
        rel = Relationship(source_id="a", target_id="b", relationship_type=rel_type)
        assert rel.relationship_type == rel_type

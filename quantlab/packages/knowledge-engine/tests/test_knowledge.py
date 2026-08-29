"""Tests for quantlab_knowledge.knowledge (KnowledgeObject)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from quantlab_knowledge.exceptions import ConfidenceError
from quantlab_knowledge.knowledge import KnowledgeObject


class TestKnowledgeObjectConstruction:
    def test_minimal_construction(self):
        k = KnowledgeObject(topic="Alpha Signal")
        assert k.topic == "Alpha Signal"
        assert k.knowledge_id != ""
        assert k.current_confidence == 0.0

    def test_immutable(self):
        k = KnowledgeObject(topic="Test")
        with pytest.raises(Exception):
            k.topic = "Changed"  # type: ignore[misc]

    def test_default_empty_collections(self):
        k = KnowledgeObject(topic="Test")
        assert k.hypothesis_ids == ()
        assert k.experiment_ids == ()
        assert k.evidence_ids == ()
        assert k.validation_ids == ()
        assert k.tags == ()
        assert k.supporting_evidence == ()
        assert k.contradicting_evidence == ()
        assert k.recommendations == ()

    def test_utc_timestamps(self):
        k = KnowledgeObject(topic="Test")
        assert k.created_at.tzinfo is not None
        assert k.updated_at.tzinfo is not None

    def test_naive_created_at_rejected(self):
        with pytest.raises(Exception):
            KnowledgeObject(topic="Test", created_at=datetime(2024, 1, 1))

    def test_unique_ids(self):
        k1 = KnowledgeObject(topic="A")
        k2 = KnowledgeObject(topic="B")
        assert k1.knowledge_id != k2.knowledge_id

    def test_with_all_fields(self):
        k = KnowledgeObject(
            topic="Full",
            hypothesis_ids=("hyp-1",),
            experiment_ids=("exp-1",),
            evidence_ids=("ev-1",),
            validation_ids=("val-1",),
            tags=("tag-a",),
        )
        assert "hyp-1" in k.hypothesis_ids
        assert "exp-1" in k.experiment_ids
        assert "ev-1" in k.evidence_ids
        assert "val-1" in k.validation_ids
        assert "tag-a" in k.tags


class TestKnowledgeObjectMutations:
    def test_add_hypothesis(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_hypothesis("hyp-1")
        assert "hyp-1" in k2.hypothesis_ids
        assert "hyp-1" not in k.hypothesis_ids

    def test_add_hypothesis_idempotent(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_hypothesis("hyp-1")
        k3 = k2.add_hypothesis("hyp-1")
        assert k3 is k2

    def test_add_experiment(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_experiment("exp-1")
        assert "exp-1" in k2.experiment_ids

    def test_add_experiment_idempotent(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_experiment("exp-1")
        assert k2.add_experiment("exp-1") is k2

    def test_add_evidence(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_evidence("ev-1")
        assert "ev-1" in k2.evidence_ids

    def test_add_evidence_idempotent(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_evidence("ev-1")
        assert k2.add_evidence("ev-1") is k2

    def test_add_validation(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_validation("val-1")
        assert "val-1" in k2.validation_ids

    def test_add_validation_idempotent(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_validation("val-1")
        assert k2.add_validation("val-1") is k2

    def test_add_supporting_evidence(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_supporting_evidence("ev-1")
        assert "ev-1" in k2.supporting_evidence
        assert "ev-1" in k2.evidence_ids

    def test_add_supporting_evidence_idempotent(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_supporting_evidence("ev-1")
        k3 = k2.add_supporting_evidence("ev-1")
        assert k3.supporting_evidence.count("ev-1") == 1

    def test_add_contradicting_evidence(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_contradicting_evidence("ev-bad")
        assert "ev-bad" in k2.contradicting_evidence
        assert k2.has_contradictions is True

    def test_add_contradicting_evidence_idempotent(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_contradicting_evidence("ev-bad")
        k3 = k2.add_contradicting_evidence("ev-bad")
        assert k3.contradicting_evidence.count("ev-bad") == 1

    def test_update_confidence(self):
        k = KnowledgeObject(topic="T")
        k2 = k.update_confidence(0.75, "review")
        assert k2.current_confidence == 0.75

    def test_update_confidence_appends(self):
        k = KnowledgeObject(topic="T")
        k = k.update_confidence(0.4, "first")
        k = k.update_confidence(0.7, "second")
        assert len(k.confidence_history) == 2

    def test_update_confidence_invalid(self):
        k = KnowledgeObject(topic="T")
        with pytest.raises(ConfidenceError):
            k.update_confidence(2.0, "bad")

    def test_add_tag(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_tag("bullish")
        assert "bullish" in k2.tags

    def test_add_tag_idempotent(self):
        k = KnowledgeObject(topic="T")
        k2 = k.add_tag("bullish")
        assert k2.add_tag("bullish") is k2

    def test_with_recommendations(self):
        k = KnowledgeObject(topic="T")
        k2 = k.with_recommendations(("Do X.", "Do Y."))
        assert k2.recommendations == ("Do X.", "Do Y.")

    def test_has_contradictions_false_by_default(self):
        k = KnowledgeObject(topic="T")
        assert k.has_contradictions is False


class TestKnowledgeObjectSerialization:
    def test_to_dict_keys(self):
        k = KnowledgeObject(topic="Alpha")
        d = k.to_dict()
        expected_keys = {
            "knowledge_id", "topic", "hypothesis_ids", "experiment_ids",
            "evidence_ids", "validation_ids", "current_confidence",
            "confidence_history", "supporting_evidence", "contradicting_evidence",
            "recommendations", "tags", "created_at", "updated_at",
        }
        assert expected_keys.issubset(d.keys())

    def test_to_dict_timestamps_are_strings(self):
        k = KnowledgeObject(topic="Test")
        d = k.to_dict()
        assert isinstance(d["created_at"], str)
        assert isinstance(d["updated_at"], str)

    def test_repr(self):
        k = KnowledgeObject(topic="My Topic")
        r = repr(k)
        assert "KnowledgeObject" in r
        assert "My Topic" in r

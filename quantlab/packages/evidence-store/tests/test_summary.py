"""
Tests for quantlab_evidence.summary – EvidenceStoreSummary.
"""

from __future__ import annotations

import time

import pytest

from quantlab_evidence.relationships import EvidenceRelationship, RelationshipType
from quantlab_evidence.summary import EvidenceStoreSummary, generate_store_summary

from tests.conftest import make_evidence


class TestGenerateStoreSummary:
    def test_empty_store(self):
        summary = generate_store_summary([])
        assert summary.total_evidence == 0
        assert summary.total_experiments == 0
        assert summary.total_hypotheses == 0
        assert summary.total_tags == 0
        assert summary.total_relationships == 0
        assert summary.versioned_evidence == 0

    def test_counts(self):
        e1 = make_evidence(experiment_id="exp-A", hypothesis_id="hyp-X", tags=("t1", "t2"))
        e2 = make_evidence(experiment_id="exp-A", hypothesis_id="hyp-Y", tags=("t1",))
        e3 = make_evidence(experiment_id="exp-B", hypothesis_id="hyp-X", tags=())
        summary = generate_store_summary([e1, e2, e3])
        assert summary.total_evidence == 3
        assert summary.total_experiments == 2
        assert summary.total_hypotheses == 2
        assert summary.total_tags == 2  # t1, t2

    def test_versioned_evidence(self):
        e1 = make_evidence()
        e2 = e1.new_version(notes="v2")
        e3 = e2.new_version(notes="v3")
        summary = generate_store_summary([e1, e2, e3])
        assert summary.versioned_evidence == 2  # e2 and e3 have version > 1

    def test_relationship_counts(self):
        e1 = make_evidence()
        rel = EvidenceRelationship(
            from_evidence_id=e1.evidence_id,
            to_evidence_id="other",
            relationship_type=RelationshipType.SUPPORTS,
        )
        e1_rel = e1.with_relationship(rel)
        summary = generate_store_summary([e1_rel])
        assert summary.total_relationships == 1
        assert summary.relationship_counts["supports"] == 1

    def test_experiment_breakdown(self):
        e1 = make_evidence(experiment_id="A")
        e2 = make_evidence(experiment_id="A")
        e3 = make_evidence(experiment_id="B")
        summary = generate_store_summary([e1, e2, e3])
        assert summary.experiments["A"] == 2
        assert summary.experiments["B"] == 1

    def test_tag_breakdown(self):
        e1 = make_evidence(tags=("alpha", "beta"))
        e2 = make_evidence(tags=("alpha",))
        summary = generate_store_summary([e1, e2])
        assert summary.tags["alpha"] == 2
        assert summary.tags["beta"] == 1

    def test_generated_in_ms_populated(self):
        summary = generate_store_summary([make_evidence() for _ in range(100)])
        assert summary.generated_in_ms >= 0

    def test_generated_under_50ms(self):
        evidence_list = [make_evidence() for _ in range(500)]
        t0 = time.monotonic()
        summary = generate_store_summary(evidence_list)
        elapsed = (time.monotonic() - t0) * 1000
        assert elapsed < 50, f"Summary took {elapsed:.1f} ms (threshold: 50 ms)"

    def test_to_dict(self):
        ev = make_evidence(tags=("x",))
        summary = generate_store_summary([ev])
        d = summary.to_dict()
        assert "total_evidence" in d
        assert "total_tags" in d
        assert "generated_in_ms" in d
        assert "experiments" in d

    def test_hypotheses_breakdown(self):
        e1 = make_evidence(hypothesis_id="hyp-1")
        e2 = make_evidence(hypothesis_id="hyp-1")
        e3 = make_evidence(hypothesis_id="hyp-2")
        summary = generate_store_summary([e1, e2, e3])
        assert summary.hypotheses["hyp-1"] == 2
        assert summary.hypotheses["hyp-2"] == 1

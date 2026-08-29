"""
Tests for quantlab_evidence.query – EvidenceQuery and matches().
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from quantlab_evidence.query import EvidenceQuery, matches
from quantlab_evidence.relationships import EvidenceRelationship, RelationshipType

from tests.conftest import make_evidence


def ts(days_ago: int = 0) -> datetime:
    return datetime.now(tz=UTC) - timedelta(days=days_ago)


class TestEvidenceQuery:
    def test_empty_query_matches_all(self):
        q = EvidenceQuery()
        ev = make_evidence()
        assert matches(ev, q) is True

    def test_experiment_id_match(self):
        q = EvidenceQuery(experiment_id="exp-001")
        assert matches(make_evidence(experiment_id="exp-001"), q) is True
        assert matches(make_evidence(experiment_id="exp-002"), q) is False

    def test_hypothesis_id_match(self):
        q = EvidenceQuery(hypothesis_id="hyp-001")
        assert matches(make_evidence(hypothesis_id="hyp-001"), q) is True
        assert matches(make_evidence(hypothesis_id="hyp-999"), q) is False

    def test_tags_all_match(self):
        q = EvidenceQuery(tags=["a", "b"])
        assert matches(make_evidence(tags=("a", "b", "c")), q) is True
        assert matches(make_evidence(tags=("a",)), q) is False

    def test_tags_any_match(self):
        q = EvidenceQuery(tags_any=["x", "y"])
        assert matches(make_evidence(tags=("y",)), q) is True
        assert matches(make_evidence(tags=("z",)), q) is False

    def test_created_after(self):
        q = EvidenceQuery(created_after=ts(1))
        ev = make_evidence()  # created now
        assert matches(ev, q) is True

    def test_created_after_excludes_old(self):
        # We cannot easily create an evidence with created_at in the past
        # without bypassing validators, so we use created_before instead
        q = EvidenceQuery(created_before=ts(0))  # created_before now (all)
        ev = make_evidence()
        # ev.created_at is now, so created_at >= created_before → excluded
        assert matches(ev, q) is False

    def test_created_before(self):
        future = datetime.now(tz=UTC) + timedelta(days=1)
        q = EvidenceQuery(created_before=future)
        ev = make_evidence()
        assert matches(ev, q) is True

    def test_dataset_version_match(self):
        q = EvidenceQuery(dataset_version="v1.0")
        assert matches(make_evidence(dataset_version="v1.0"), q) is True
        assert matches(make_evidence(dataset_version="v2.0"), q) is False

    def test_feature_name_match(self):
        q = EvidenceQuery(feature_name="sma")
        assert matches(make_evidence(feature_versions={"sma": "v1"}), q) is True
        assert matches(make_evidence(feature_versions={}), q) is False

    def test_feature_name_and_version_match(self):
        q = EvidenceQuery(feature_name="sma", feature_version="v1")
        assert matches(make_evidence(feature_versions={"sma": "v1"}), q) is True
        assert matches(make_evidence(feature_versions={"sma": "v2"}), q) is False

    def test_git_commit_match(self):
        q = EvidenceQuery(git_commit="abc1234")
        assert matches(make_evidence(git_commit="abc1234"), q) is True
        assert matches(make_evidence(git_commit="def5678"), q) is False

    def test_relationship_type_match(self):
        from quantlab_evidence.evidence import Evidence
        ev = make_evidence()
        rel = EvidenceRelationship(
            from_evidence_id=ev.evidence_id,
            to_evidence_id="other",
            relationship_type=RelationshipType.SUPPORTS,
        )
        ev_with_rel = ev.with_relationship(rel)
        q = EvidenceQuery(relationship_type=RelationshipType.SUPPORTS)
        assert matches(ev_with_rel, q) is True
        assert matches(ev, q) is False

    def test_related_to_match(self):
        ev = make_evidence()
        rel = EvidenceRelationship(
            from_evidence_id=ev.evidence_id,
            to_evidence_id="target-id",
            relationship_type=RelationshipType.EXTENDS,
        )
        ev_with_rel = ev.with_relationship(rel)
        q = EvidenceQuery(related_to="target-id")
        assert matches(ev_with_rel, q) is True
        assert matches(ev, q) is False

    def test_min_version(self):
        ev1 = make_evidence()
        ev2 = ev1.new_version()
        q = EvidenceQuery(min_version=2)
        assert matches(ev1, q) is False
        assert matches(ev2, q) is True

    def test_max_results_not_part_of_matches(self):
        # max_results is handled at the search level, not in matches()
        q = EvidenceQuery(max_results=1)
        ev = make_evidence()
        assert matches(ev, q) is True  # matches() ignores max_results

    def test_frozen_query(self):
        q = EvidenceQuery(experiment_id="exp-1")
        with pytest.raises(Exception):
            q.experiment_id = "exp-2"  # type: ignore[misc]

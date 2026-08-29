"""
Tests for quantlab_evidence.search – EvidenceSearchEngine.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from quantlab_evidence.query import EvidenceQuery
from quantlab_evidence.relationships import EvidenceRelationship, RelationshipType
from quantlab_evidence.search import EvidenceSearchEngine, _text_matches

from tests.conftest import make_evidence


def _engine(*evidence_list) -> EvidenceSearchEngine:
    return EvidenceSearchEngine(list(evidence_list))


class TestEvidenceSearchEngine:
    def test_empty_engine(self):
        engine = EvidenceSearchEngine([])
        results = engine.query(EvidenceQuery())
        assert results == []

    def test_query_no_filter_returns_all(self):
        e1 = make_evidence()
        e2 = make_evidence()
        engine = _engine(e1, e2)
        results = engine.query(EvidenceQuery())
        assert len(results) == 2

    def test_query_newest_first(self):
        import time

        e1 = make_evidence()
        time.sleep(0.01)
        e2 = make_evidence()
        engine = _engine(e1, e2)
        results = engine.query(EvidenceQuery())
        # e2 created later → should be first
        assert results[0].evidence_id == e2.evidence_id

    def test_query_by_experiment(self):
        e1 = make_evidence(experiment_id="exp-A")
        e2 = make_evidence(experiment_id="exp-B")
        engine = _engine(e1, e2)
        results = engine.query(EvidenceQuery(experiment_id="exp-A"))
        assert len(results) == 1
        assert results[0].evidence_id == e1.evidence_id

    def test_query_with_text(self):
        e1 = make_evidence(notes="interesting finding")
        e2 = make_evidence(notes="nothing relevant")
        engine = _engine(e1, e2)
        results = engine.query(EvidenceQuery(), text="interesting")
        assert len(results) == 1
        assert results[0].evidence_id == e1.evidence_id

    def test_query_max_results(self):
        evidences = [make_evidence() for _ in range(10)]
        engine = EvidenceSearchEngine(evidences)
        results = engine.query(EvidenceQuery(max_results=3))
        assert len(results) == 3

    def test_search_text_empty_string_returns_all(self):
        e1 = make_evidence()
        e2 = make_evidence()
        engine = _engine(e1, e2)
        results = engine.search_text("")
        assert len(results) == 2

    def test_search_text_whitespace_returns_all(self):
        e1 = make_evidence()
        engine = _engine(e1)
        results = engine.search_text("   ")
        assert len(results) == 1

    def test_search_text_notes(self):
        ev = make_evidence(notes="SMA crossover outperforms")
        engine = _engine(ev)
        assert len(engine.search_text("SMA")) == 1
        assert len(engine.search_text("nonexistent")) == 0

    def test_search_text_tags(self):
        ev = make_evidence(tags=("production", "v2"))
        engine = _engine(ev)
        assert len(engine.search_text("production")) == 1

    def test_search_text_experiment_id(self):
        ev = make_evidence(experiment_id="unique-exp-xyz")
        engine = _engine(ev)
        assert len(engine.search_text("unique-exp-xyz")) == 1

    def test_search_text_hypothesis_id(self):
        ev = make_evidence(hypothesis_id="hyp-special")
        engine = _engine(ev)
        assert len(engine.search_text("hyp-special")) == 1

    def test_filter_by(self):
        e1 = make_evidence(experiment_id="exp-1")
        e2 = make_evidence(experiment_id="exp-2")
        engine = _engine(e1, e2)
        results = engine.filter_by(experiment_id="exp-1")
        assert len(results) == 1
        assert results[0].evidence_id == e1.evidence_id

    def test_text_matches_case_insensitive(self):
        ev = make_evidence(notes="UPPER lower Mixed")
        assert _text_matches(ev, "upper") is True
        assert _text_matches(ev, "LOWER") is True
        assert _text_matches(ev, "mixed") is True

"""
Tests for quantlab_evidence.registry – EvidenceRegistry.
"""

from __future__ import annotations

import pytest

from quantlab_evidence.registry import EvidenceRegistry

from tests.conftest import make_evidence


class TestEvidenceRegistry:
    def test_add_and_get(self):
        reg = EvidenceRegistry()
        ev = make_evidence()
        reg.add(ev)
        assert reg.get(ev.evidence_id) is ev

    def test_get_missing_returns_none(self):
        reg = EvidenceRegistry()
        assert reg.get("nonexistent") is None

    def test_exists_true(self):
        reg = EvidenceRegistry()
        ev = make_evidence()
        reg.add(ev)
        assert reg.exists(ev.evidence_id) is True

    def test_exists_false(self):
        reg = EvidenceRegistry()
        assert reg.exists("missing") is False

    def test_count(self):
        reg = EvidenceRegistry()
        assert reg.count() == 0
        reg.add(make_evidence())
        assert reg.count() == 1
        reg.add(make_evidence())
        assert reg.count() == 2

    def test_all(self):
        reg = EvidenceRegistry()
        e1 = make_evidence(experiment_id="exp-1")
        e2 = make_evidence(experiment_id="exp-2")
        reg.add(e1)
        reg.add(e2)
        all_ev = reg.all()
        ids = {e.evidence_id for e in all_ev}
        assert e1.evidence_id in ids
        assert e2.evidence_id in ids

    def test_by_experiment(self):
        reg = EvidenceRegistry()
        e1 = make_evidence(experiment_id="exp-A")
        e2 = make_evidence(experiment_id="exp-A")
        e3 = make_evidence(experiment_id="exp-B")
        for e in [e1, e2, e3]:
            reg.add(e)
        results = reg.by_experiment("exp-A")
        ids = {e.evidence_id for e in results}
        assert e1.evidence_id in ids
        assert e2.evidence_id in ids
        assert e3.evidence_id not in ids

    def test_by_hypothesis(self):
        reg = EvidenceRegistry()
        e1 = make_evidence(hypothesis_id="hyp-X")
        e2 = make_evidence(hypothesis_id="hyp-Y")
        reg.add(e1)
        reg.add(e2)
        results = reg.by_hypothesis("hyp-X")
        assert len(results) == 1
        assert results[0].evidence_id == e1.evidence_id

    def test_by_tag(self):
        reg = EvidenceRegistry()
        e1 = make_evidence(tags=("alpha", "beta"))
        e2 = make_evidence(tags=("beta",))
        e3 = make_evidence(tags=("gamma",))
        for e in [e1, e2, e3]:
            reg.add(e)
        alpha_results = {e.evidence_id for e in reg.by_tag("alpha")}
        beta_results = {e.evidence_id for e in reg.by_tag("beta")}
        assert alpha_results == {e1.evidence_id}
        assert e1.evidence_id in beta_results
        assert e2.evidence_id in beta_results

    def test_remove(self):
        reg = EvidenceRegistry()
        ev = make_evidence()
        reg.add(ev)
        assert reg.count() == 1
        reg.remove(ev.evidence_id)
        assert reg.count() == 0
        assert reg.get(ev.evidence_id) is None

    def test_remove_nonexistent_noop(self):
        reg = EvidenceRegistry()
        reg.remove("nonexistent")  # should not raise

    def test_clear(self):
        reg = EvidenceRegistry()
        for _ in range(5):
            reg.add(make_evidence())
        reg.clear()
        assert reg.count() == 0
        assert reg.all() == []

    def test_version_chain_single(self):
        reg = EvidenceRegistry()
        e1 = make_evidence()
        reg.add(e1)
        chain = reg.version_chain(e1.evidence_id)
        assert len(chain) == 1
        assert chain[0].evidence_id == e1.evidence_id

    def test_version_chain_multi(self):
        reg = EvidenceRegistry()
        e1 = make_evidence()
        e2 = e1.new_version(notes="v2")
        e3 = e2.new_version(notes="v3")
        for e in [e1, e2, e3]:
            reg.add(e)
        chain = reg.version_chain(e3.evidence_id)
        ids = [e.evidence_id for e in chain]
        assert ids == [e1.evidence_id, e2.evidence_id, e3.evidence_id]

    def test_by_experiment_missing_key_returns_empty(self):
        reg = EvidenceRegistry()
        assert reg.by_experiment("nonexistent") == []

    def test_by_hypothesis_missing_key_returns_empty(self):
        reg = EvidenceRegistry()
        assert reg.by_hypothesis("nonexistent") == []

    def test_by_tag_missing_key_returns_empty(self):
        reg = EvidenceRegistry()
        assert reg.by_tag("nonexistent") == []

"""
Tests for quantlab_evidence.store – EvidenceStore (filesystem backend).
"""

from __future__ import annotations

import json
import os
import time

import pytest

from kernel.events import EventDispatcher
from quantlab_evidence.evidence import Evidence
from quantlab_evidence.exceptions import (
    EvidenceAlreadyExistsException,
    EvidenceChecksumException,
    EvidenceNotFoundException,
)
from quantlab_evidence.query import EvidenceQuery
from quantlab_evidence.relationships import EvidenceRelationship, RelationshipType
from quantlab_evidence.store import EvidenceStore, _build_meta, _read_json, _write_json

from tests.conftest import make_evidence


# ---------------------------------------------------------------------------
# Store construction
# ---------------------------------------------------------------------------


class TestStoreConstruction:
    def test_creates_root_dir(self, tmp_store_dir):
        assert not os.path.isdir(tmp_store_dir)
        EvidenceStore(tmp_store_dir)
        assert os.path.isdir(tmp_store_dir)

    def test_initialises_empty(self, store):
        assert store.count() == 0

    def test_loads_existing_on_init(self, tmp_store_dir, dispatcher):
        # First store: save evidence
        s1 = EvidenceStore(tmp_store_dir, dispatcher=dispatcher)
        ev = make_evidence()
        s1.save(ev)
        # Second store: should reload from disk
        s2 = EvidenceStore(tmp_store_dir, dispatcher=dispatcher)
        assert s2.count() == 1
        assert s2.exists(ev.evidence_id)

    def test_no_dispatcher_events_suppressed(self, tmp_store_dir):
        store = EvidenceStore(tmp_store_dir)
        ev = make_evidence()
        store.save(ev)  # should not raise even without dispatcher


# ---------------------------------------------------------------------------
# save()
# ---------------------------------------------------------------------------


class TestStoreSave:
    def test_save_returns_evidence(self, store, sample_evidence):
        result = store.save(sample_evidence)
        assert result is sample_evidence

    def test_save_increments_count(self, store, sample_evidence):
        store.save(sample_evidence)
        assert store.count() == 1

    def test_save_creates_directory(self, store, sample_evidence, tmp_store_dir):
        store.save(sample_evidence)
        ev_dir = os.path.join(tmp_store_dir, sample_evidence.evidence_id)
        assert os.path.isdir(ev_dir)

    def test_save_writes_evidence_json(self, store, sample_evidence, tmp_store_dir):
        store.save(sample_evidence)
        ev_path = os.path.join(tmp_store_dir, sample_evidence.evidence_id, "evidence.json")
        assert os.path.isfile(ev_path)
        data = json.loads(open(ev_path).read())
        assert data["evidence_id"] == sample_evidence.evidence_id

    def test_save_writes_meta_json(self, store, sample_evidence, tmp_store_dir):
        store.save(sample_evidence)
        meta_path = os.path.join(tmp_store_dir, sample_evidence.evidence_id, ".meta.json")
        assert os.path.isfile(meta_path)

    def test_save_duplicate_raises(self, store, sample_evidence):
        store.save(sample_evidence)
        with pytest.raises(EvidenceAlreadyExistsException):
            store.save(sample_evidence)

    def test_save_publishes_created_event(self, store, sample_evidence, dispatcher):
        received = []
        dispatcher.subscribe("evidence.created", lambda e: received.append(e))
        store.save(sample_evidence)
        assert len(received) == 1

    def test_save_publishes_updated_event_for_version(self, store, sample_evidence, dispatcher):
        store.save(sample_evidence)
        v2 = sample_evidence.new_version(notes="v2")
        received = []
        dispatcher.subscribe("evidence.updated", lambda e: received.append(e))
        store.save(v2)
        assert len(received) == 1

    def test_save_multiple_versions(self, store):
        e1 = make_evidence()
        e2 = e1.new_version(notes="v2")
        e3 = e2.new_version(notes="v3")
        store.save(e1)
        store.save(e2)
        store.save(e3)
        assert store.count() == 3


# ---------------------------------------------------------------------------
# load()
# ---------------------------------------------------------------------------


class TestStoreLoad:
    def test_load_returns_evidence(self, store, sample_evidence):
        store.save(sample_evidence)
        loaded = store.load(sample_evidence.evidence_id)
        assert loaded.evidence_id == sample_evidence.evidence_id

    def test_load_preserves_all_fields(self, store):
        ev = make_evidence(
            metrics={"sharpe": 1.0},
            tags=("prod",),
            notes="note",
            artifacts={"out": "/path"},
        )
        store.save(ev)
        loaded = store.load(ev.evidence_id)
        assert loaded.metrics == ev.metrics
        assert set(loaded.tags) == set(ev.tags)
        assert loaded.notes == ev.notes

    def test_load_missing_raises(self, store):
        with pytest.raises(EvidenceNotFoundException):
            store.load("nonexistent-id")

    def test_load_from_disk_on_registry_miss(self, tmp_store_dir):
        """Test loading from disk when evidence is not in memory registry."""
        s1 = EvidenceStore(tmp_store_dir)
        ev = make_evidence()
        s1.save(ev)
        # Remove from in-memory registry manually
        s1._registry.remove(ev.evidence_id)
        # Should still load from disk
        loaded = s1.load(ev.evidence_id)
        assert loaded.evidence_id == ev.evidence_id

    def test_load_checksum_failure(self, store, tmp_store_dir):
        ev = make_evidence()
        store.save(ev)
        # Tamper with the file
        ev_path = os.path.join(tmp_store_dir, ev.evidence_id, "evidence.json")
        data = json.loads(open(ev_path).read())
        data["notes"] = "tampered"
        data["checksum"] = "badhash"
        with open(ev_path, "w") as f:
            json.dump(data, f)
        # Remove from registry to force disk load
        store._registry.remove(ev.evidence_id)
        with pytest.raises(EvidenceChecksumException):
            store.load(ev.evidence_id)

    def test_load_checksum_disabled(self, tmp_store_dir):
        """With verify_checksums=False, tampered files load without error."""
        store = EvidenceStore(tmp_store_dir, verify_checksums=False)
        ev = make_evidence()
        store.save(ev)
        ev_path = os.path.join(tmp_store_dir, ev.evidence_id, "evidence.json")
        data = json.loads(open(ev_path).read())
        data["checksum"] = "badhash"
        with open(ev_path, "w") as f:
            json.dump(data, f)
        store._registry.remove(ev.evidence_id)
        # Should NOT raise
        loaded = store.load(ev.evidence_id)
        assert loaded.evidence_id == ev.evidence_id


# ---------------------------------------------------------------------------
# exists()
# ---------------------------------------------------------------------------


class TestStoreExists:
    def test_exists_true(self, store, sample_evidence):
        store.save(sample_evidence)
        assert store.exists(sample_evidence.evidence_id) is True

    def test_exists_false(self, store):
        assert store.exists("nonexistent") is False


# ---------------------------------------------------------------------------
# delete()
# ---------------------------------------------------------------------------


class TestStoreDelete:
    def test_delete_removes_from_count(self, store, sample_evidence):
        store.save(sample_evidence)
        store.delete(sample_evidence.evidence_id)
        assert store.count() == 0

    def test_delete_makes_exists_false(self, store, sample_evidence):
        store.save(sample_evidence)
        store.delete(sample_evidence.evidence_id)
        assert store.exists(sample_evidence.evidence_id) is False

    def test_delete_missing_raises(self, store):
        with pytest.raises(EvidenceNotFoundException):
            store.delete("nonexistent")

    def test_delete_writes_marker_file(self, store, sample_evidence, tmp_store_dir):
        store.save(sample_evidence)
        store.delete(sample_evidence.evidence_id)
        marker = os.path.join(tmp_store_dir, sample_evidence.evidence_id, ".deleted")
        assert os.path.isfile(marker)

    def test_delete_preserves_evidence_json(self, store, sample_evidence, tmp_store_dir):
        """Soft delete: JSON is kept, only marker written."""
        store.save(sample_evidence)
        store.delete(sample_evidence.evidence_id)
        ev_path = os.path.join(tmp_store_dir, sample_evidence.evidence_id, "evidence.json")
        assert os.path.isfile(ev_path)

    def test_delete_publishes_event(self, store, sample_evidence, dispatcher):
        store.save(sample_evidence)
        received = []
        dispatcher.subscribe("evidence.deleted", lambda e: received.append(e))
        store.delete(sample_evidence.evidence_id)
        assert len(received) == 1

    def test_deleted_not_loaded_on_reinit(self, tmp_store_dir, dispatcher):
        s1 = EvidenceStore(tmp_store_dir, dispatcher=dispatcher)
        ev = make_evidence()
        s1.save(ev)
        s1.delete(ev.evidence_id)
        s2 = EvidenceStore(tmp_store_dir, dispatcher=dispatcher)
        assert s2.count() == 0


# ---------------------------------------------------------------------------
# list()
# ---------------------------------------------------------------------------


class TestStoreList:
    def test_list_all(self, store):
        e1 = make_evidence()
        e2 = make_evidence()
        store.save(e1)
        store.save(e2)
        results = store.list()
        ids = {e.evidence_id for e in results}
        assert e1.evidence_id in ids
        assert e2.evidence_id in ids

    def test_list_newest_first(self, store):
        e1 = make_evidence()
        time.sleep(0.01)
        e2 = make_evidence()
        store.save(e1)
        store.save(e2)
        results = store.list()
        assert results[0].evidence_id == e2.evidence_id

    def test_list_by_experiment_id(self, store):
        e1 = make_evidence(experiment_id="exp-A")
        e2 = make_evidence(experiment_id="exp-B")
        store.save(e1)
        store.save(e2)
        results = store.list(experiment_id="exp-A")
        assert len(results) == 1
        assert results[0].evidence_id == e1.evidence_id

    def test_list_by_hypothesis_id(self, store):
        e1 = make_evidence(hypothesis_id="hyp-X")
        e2 = make_evidence(hypothesis_id="hyp-Y")
        store.save(e1)
        store.save(e2)
        results = store.list(hypothesis_id="hyp-X")
        assert len(results) == 1

    def test_list_by_tag(self, store):
        e1 = make_evidence(tags=("alpha",))
        e2 = make_evidence(tags=("beta",))
        store.save(e1)
        store.save(e2)
        results = store.list(tag="alpha")
        assert len(results) == 1
        assert results[0].evidence_id == e1.evidence_id

    def test_list_empty(self, store):
        assert store.list() == []


# ---------------------------------------------------------------------------
# search()
# ---------------------------------------------------------------------------


class TestStoreSearch:
    def test_search_by_query(self, store):
        e1 = make_evidence(experiment_id="exp-1")
        e2 = make_evidence(experiment_id="exp-2")
        store.save(e1)
        store.save(e2)
        results = store.search(EvidenceQuery(experiment_id="exp-1"))
        assert len(results) == 1
        assert results[0].evidence_id == e1.evidence_id

    def test_search_with_text(self, store):
        e1 = make_evidence(notes="unique needle")
        e2 = make_evidence(notes="haystack only")
        store.save(e1)
        store.save(e2)
        results = store.search(EvidenceQuery(), text="needle")
        assert len(results) == 1
        assert results[0].evidence_id == e1.evidence_id


# ---------------------------------------------------------------------------
# filter()
# ---------------------------------------------------------------------------


class TestStoreFilter:
    def test_filter_by_experiment(self, store):
        e1 = make_evidence(experiment_id="x")
        e2 = make_evidence(experiment_id="y")
        store.save(e1)
        store.save(e2)
        results = store.filter(experiment_id="x")
        assert len(results) == 1

    def test_filter_by_tags(self, store):
        e1 = make_evidence(tags=("prod",))
        e2 = make_evidence(tags=("dev",))
        store.save(e1)
        store.save(e2)
        results = store.filter(tags=["prod"])
        assert len(results) == 1
        assert results[0].evidence_id == e1.evidence_id


# ---------------------------------------------------------------------------
# summary()
# ---------------------------------------------------------------------------


class TestStoreSummary:
    def test_summary_empty(self, store):
        s = store.summary()
        assert s.total_evidence == 0

    def test_summary_counts(self, store):
        store.save(make_evidence(experiment_id="exp-A"))
        store.save(make_evidence(experiment_id="exp-A"))
        store.save(make_evidence(experiment_id="exp-B"))
        s = store.summary()
        assert s.total_evidence == 3
        assert s.total_experiments == 2

    def test_summary_under_50ms(self, store):
        for _ in range(100):
            store.save(make_evidence())
        t0 = time.monotonic()
        store.summary()
        elapsed = (time.monotonic() - t0) * 1000
        assert elapsed < 50


# ---------------------------------------------------------------------------
# version_chain()
# ---------------------------------------------------------------------------


class TestStoreVersionChain:
    def test_single_version_chain(self, store):
        ev = make_evidence()
        store.save(ev)
        chain = store.version_chain(ev.evidence_id)
        assert len(chain) == 1

    def test_multi_version_chain(self, store):
        e1 = make_evidence()
        e2 = e1.new_version(notes="v2")
        e3 = e2.new_version(notes="v3")
        for e in [e1, e2, e3]:
            store.save(e)
        chain = store.version_chain(e3.evidence_id)
        assert len(chain) == 3
        assert chain[0].evidence_id == e1.evidence_id
        assert chain[-1].evidence_id == e3.evidence_id


# ---------------------------------------------------------------------------
# Helpers (_write_json, _read_json, _build_meta)
# ---------------------------------------------------------------------------


class TestStoreHelpers:
    def test_write_read_json(self, tmp_path):
        path = str(tmp_path / "test.json")
        data = {"key": "value", "num": 42}
        _write_json(path, data)
        result = _read_json(path)
        assert result == data

    def test_build_meta(self):
        ev = make_evidence()
        meta = _build_meta(ev)
        assert meta["evidence_id"] == ev.evidence_id
        assert meta["version"] == 1
        assert meta["experiment_id"] == ev.experiment_id
        assert "stored_at" in meta
        assert "checksum" in meta

    def test_startup_skips_invalid_dirs(self, tmp_store_dir):
        """Startup should log warning and skip dirs without evidence.json."""
        os.makedirs(tmp_store_dir, exist_ok=True)
        # Create a directory that looks like evidence but has no evidence.json
        bad_dir = os.path.join(tmp_store_dir, "bad-evidence-id")
        os.makedirs(bad_dir)
        # Should initialise without error, just skip the bad dir
        store = EvidenceStore(tmp_store_dir)
        assert store.count() == 0

    def test_publish_suppressed_on_dispatcher_error(self, tmp_store_dir):
        """Even if dispatcher raises, save() should complete successfully."""
        class BadDispatcher:
            def publish(self, *args, **kwargs):
                raise RuntimeError("dispatcher exploded")
            def subscribe(self, *args, **kwargs):
                pass

        store = EvidenceStore(tmp_store_dir, dispatcher=BadDispatcher())  # type: ignore
        ev = make_evidence()
        # Should not raise
        store.save(ev)
        assert store.count() == 1

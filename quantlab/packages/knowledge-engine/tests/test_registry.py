"""Tests for quantlab_knowledge.registry (KnowledgeRegistry)."""

from __future__ import annotations

import threading

import pytest

from quantlab_knowledge.exceptions import DuplicateKnowledgeError, KnowledgeNotFoundError
from quantlab_knowledge.knowledge import KnowledgeObject
from quantlab_knowledge.registry import KnowledgeRegistry


def make_k(topic: str = "Test") -> KnowledgeObject:
    return KnowledgeObject(topic=topic)


class TestKnowledgeRegistryBasic:
    def test_register_and_get(self):
        reg = KnowledgeRegistry()
        k = make_k()
        reg.register(k)
        assert reg.get(k.knowledge_id) is k

    def test_duplicate_raises(self):
        reg = KnowledgeRegistry()
        k = make_k()
        reg.register(k)
        with pytest.raises(DuplicateKnowledgeError):
            reg.register(k)

    def test_get_missing_raises(self):
        reg = KnowledgeRegistry()
        with pytest.raises(KnowledgeNotFoundError):
            reg.get("no-such-id")

    def test_get_or_none_missing(self):
        reg = KnowledgeRegistry()
        assert reg.get_or_none("no-such-id") is None

    def test_contains(self):
        reg = KnowledgeRegistry()
        k = make_k()
        reg.register(k)
        assert reg.contains(k.knowledge_id) is True
        assert reg.contains("other") is False

    def test_len(self):
        reg = KnowledgeRegistry()
        reg.register(make_k("A"))
        reg.register(make_k("B"))
        assert len(reg) == 2

    def test_ids(self):
        reg = KnowledgeRegistry()
        k = make_k()
        reg.register(k)
        assert k.knowledge_id in reg.ids()

    def test_all(self):
        reg = KnowledgeRegistry()
        k1 = make_k("A")
        k2 = make_k("B")
        reg.register(k1)
        reg.register(k2)
        all_k = reg.all()
        assert len(all_k) == 2

    def test_clear(self):
        reg = KnowledgeRegistry()
        reg.register(make_k())
        reg.clear()
        assert len(reg) == 0

    def test_remove_existing(self):
        reg = KnowledgeRegistry()
        k = make_k()
        reg.register(k)
        assert reg.remove(k.knowledge_id) is True
        assert reg.contains(k.knowledge_id) is False

    def test_remove_missing(self):
        reg = KnowledgeRegistry()
        assert reg.remove("no-such-id") is False

    def test_update(self):
        reg = KnowledgeRegistry()
        k = make_k()
        reg.register(k)
        k2 = k.add_tag("updated")
        reg.update(k2)
        stored = reg.get(k.knowledge_id)
        assert "updated" in stored.tags

    def test_update_missing_raises(self):
        reg = KnowledgeRegistry()
        k = make_k()
        with pytest.raises(KnowledgeNotFoundError):
            reg.update(k)

    def test_upsert_new(self):
        reg = KnowledgeRegistry()
        k = make_k()
        reg.upsert(k)
        assert reg.contains(k.knowledge_id)

    def test_upsert_existing(self):
        reg = KnowledgeRegistry()
        k = make_k()
        reg.register(k)
        k2 = k.add_tag("x")
        reg.upsert(k2)
        assert "x" in reg.get(k.knowledge_id).tags

    def test_contains_dunder(self):
        reg = KnowledgeRegistry()
        k = make_k()
        reg.register(k)
        assert k.knowledge_id in reg

    def test_iteration(self):
        reg = KnowledgeRegistry()
        k1 = make_k("A")
        k2 = make_k("B")
        reg.register(k1)
        reg.register(k2)
        topics = {k.topic for k in reg}
        assert topics == {"A", "B"}

    def test_repr(self):
        reg = KnowledgeRegistry()
        reg.register(make_k())
        assert "KnowledgeRegistry" in repr(reg)
        assert "1" in repr(reg)


class TestKnowledgeRegistryThreadSafety:
    def test_concurrent_register(self):
        reg = KnowledgeRegistry()
        errors: list[Exception] = []

        def register_batch(n: int) -> None:
            for _ in range(n):
                try:
                    reg.register(make_k())
                except Exception as e:
                    errors.append(e)

        threads = [threading.Thread(target=register_batch, args=(20,)) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert len(errors) == 0
        assert len(reg) == 100

    def test_concurrent_read_write(self):
        reg = KnowledgeRegistry()
        k = make_k()
        reg.register(k)

        stop = threading.Event()
        failures: list[str] = []

        def reader() -> None:
            while not stop.is_set():
                obj = reg.get_or_none(k.knowledge_id)
                if obj is None:
                    failures.append("None returned")

        def writer() -> None:
            for i in range(20):
                updated = reg.get(k.knowledge_id).add_tag(f"tag-{i}")
                reg.update(updated)

        r = threading.Thread(target=reader)
        w = threading.Thread(target=writer)
        r.start()
        w.start()
        w.join()
        stop.set()
        r.join()
        assert failures == []

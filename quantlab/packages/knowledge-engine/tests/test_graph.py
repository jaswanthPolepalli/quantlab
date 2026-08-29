"""Tests for quantlab_knowledge.graph (KnowledgeGraph)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from quantlab_knowledge.exceptions import GraphError
from quantlab_knowledge.graph import KnowledgeGraph
from quantlab_knowledge.relationships import Relationship, RelationshipType


def make_rel(
    src: str = "a",
    tgt: str = "b",
    rel_type: RelationshipType = RelationshipType.SUPPORTS,
) -> Relationship:
    return Relationship(source_id=src, target_id=tgt, relationship_type=rel_type)


class TestKnowledgeGraphBasic:
    def test_empty_graph(self):
        g = KnowledgeGraph()
        assert g.edge_count == 0
        assert g.node_count == 0

    def test_add_relationship(self):
        g = KnowledgeGraph()
        rel = make_rel()
        g.add_relationship(rel)
        assert g.edge_count == 1

    def test_duplicate_id_raises(self):
        g = KnowledgeGraph()
        rel = make_rel()
        g.add_relationship(rel)
        with pytest.raises(GraphError):
            g.add_relationship(rel)

    def test_get_relationship(self):
        g = KnowledgeGraph()
        rel = make_rel()
        g.add_relationship(rel)
        found = g.get_relationship(rel.relationship_id)
        assert found == rel

    def test_get_missing_returns_none(self):
        g = KnowledgeGraph()
        assert g.get_relationship("does-not-exist") is None

    def test_remove_relationship(self):
        g = KnowledgeGraph()
        rel = make_rel()
        g.add_relationship(rel)
        removed = g.remove_relationship(rel.relationship_id)
        assert removed is True
        assert g.edge_count == 0

    def test_remove_missing_returns_false(self):
        g = KnowledgeGraph()
        assert g.remove_relationship("no-such-id") is False

    def test_node_count(self):
        g = KnowledgeGraph()
        g.add_relationship(make_rel("a", "b"))
        g.add_relationship(make_rel("b", "c"))
        # a, b, c
        assert g.node_count == 3

    def test_all_relationships(self):
        g = KnowledgeGraph()
        r1 = make_rel("a", "b")
        r2 = make_rel("b", "c")
        g.add_relationship(r1)
        g.add_relationship(r2)
        all_rels = g.all_relationships()
        assert len(all_rels) == 2


class TestKnowledgeGraphTraversal:
    def test_relationships_from(self):
        g = KnowledgeGraph()
        rel = make_rel("src", "tgt")
        g.add_relationship(rel)
        from_src = g.relationships_from("src")
        assert len(from_src) == 1
        assert from_src[0] == rel

    def test_relationships_to(self):
        g = KnowledgeGraph()
        rel = make_rel("src", "tgt")
        g.add_relationship(rel)
        to_tgt = g.relationships_to("tgt")
        assert len(to_tgt) == 1

    def test_relationships_of_type(self):
        g = KnowledgeGraph()
        g.add_relationship(make_rel("a", "b", RelationshipType.SUPPORTS))
        g.add_relationship(make_rel("a", "c", RelationshipType.CONTRADICTS))
        supports = g.relationships_of_type(RelationshipType.SUPPORTS)
        assert len(supports) == 1

    def test_neighbours(self):
        g = KnowledgeGraph()
        g.add_relationship(make_rel("a", "b"))
        g.add_relationship(make_rel("a", "c"))
        neighbours = g.neighbours("a")
        assert set(neighbours) == {"b", "c"}

    def test_predecessors(self):
        g = KnowledgeGraph()
        g.add_relationship(make_rel("a", "c"))
        g.add_relationship(make_rel("b", "c"))
        preds = g.predecessors("c")
        assert set(preds) == {"a", "b"}

    def test_contradictions_for(self):
        g = KnowledgeGraph()
        g.add_relationship(make_rel("ev1", "k1", RelationshipType.CONTRADICTS))
        g.add_relationship(make_rel("k1", "ev2", RelationshipType.CONTRADICTS))
        g.add_relationship(make_rel("k1", "ev3", RelationshipType.SUPPORTS))
        contras = g.contradictions_for("k1")
        assert len(contras) == 2

    def test_supporting_for(self):
        g = KnowledgeGraph()
        g.add_relationship(make_rel("ev1", "k1", RelationshipType.SUPPORTS))
        g.add_relationship(make_rel("ev2", "k1", RelationshipType.CONTRADICTS))
        supports = g.supporting_for("k1")
        assert len(supports) == 1

    def test_empty_traversal(self):
        g = KnowledgeGraph()
        assert g.relationships_from("nonexistent") == []
        assert g.relationships_to("nonexistent") == []
        assert g.neighbours("nonexistent") == []
        assert g.predecessors("nonexistent") == []


class TestKnowledgeGraphPersistence:
    def test_save_and_load(self, tmp_path: Path):
        g = KnowledgeGraph(name="my-graph")
        g.add_relationship(make_rel("a", "b", RelationshipType.SUPPORTS))
        g.add_relationship(make_rel("b", "c", RelationshipType.EXTENDS))
        save_path = tmp_path / "graph.json"
        g.save(save_path)
        assert save_path.exists()

        g2 = KnowledgeGraph.load(save_path)
        assert g2.name == "my-graph"
        assert g2.edge_count == 2

    def test_load_missing_file(self, tmp_path: Path):
        with pytest.raises(GraphError):
            KnowledgeGraph.load(tmp_path / "no-such-file.json")

    def test_load_invalid_json(self, tmp_path: Path):
        p = tmp_path / "bad.json"
        p.write_text("not json", encoding="utf-8")
        with pytest.raises(GraphError):
            KnowledgeGraph.load(p)

    def test_to_dict(self):
        g = KnowledgeGraph(name="g1")
        g.add_relationship(make_rel())
        d = g.to_dict()
        assert d["name"] == "g1"
        assert len(d["relationships"]) == 1

    def test_repr(self):
        g = KnowledgeGraph(name="test-graph")
        r = repr(g)
        assert "test-graph" in r

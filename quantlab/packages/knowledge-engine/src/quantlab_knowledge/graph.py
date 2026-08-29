"""
quantlab_knowledge.graph
=========================
In-memory, filesystem-serialisable Knowledge Graph.

The graph stores directed :class:`~quantlab_knowledge.relationships.Relationship`
edges indexed for O(1) lookup by relationship_id and O(n_edges) traversal
by source / target / type.

Thread Safety
-------------
All mutation methods acquire an internal ``threading.RLock``.
"""

from __future__ import annotations

import json
import threading
from collections import defaultdict
from pathlib import Path
from typing import Any

from quantlab_knowledge.exceptions import GraphError, RelationshipError
from quantlab_knowledge.relationships import Relationship, RelationshipType


class KnowledgeGraph:
    """Directed graph of Knowledge relationships.

    Parameters
    ----------
    name:
        Optional human-readable graph name.
    """

    def __init__(self, name: str = "knowledge-graph") -> None:
        self.name = name
        self._lock = threading.RLock()
        # Primary index: relationship_id -> Relationship   (O(1) lookup)
        self._by_id: dict[str, Relationship] = {}
        # Secondary indexes for traversal
        self._by_source: dict[str, list[str]] = defaultdict(list)
        self._by_target: dict[str, list[str]] = defaultdict(list)
        self._by_type: dict[str, list[str]] = defaultdict(list)

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------

    def add_relationship(self, relationship: Relationship) -> None:
        """Add a :class:`Relationship` to the graph.

        Raises
        ------
        GraphError
            If a relationship with the same ID already exists.
        """
        with self._lock:
            if relationship.relationship_id in self._by_id:
                raise GraphError(
                    f"Relationship already exists: {relationship.relationship_id!r}"
                )
            self._by_id[relationship.relationship_id] = relationship
            self._by_source[relationship.source_id].append(relationship.relationship_id)
            self._by_target[relationship.target_id].append(relationship.relationship_id)
            self._by_type[relationship.relationship_type.value].append(
                relationship.relationship_id
            )

    def remove_relationship(self, relationship_id: str) -> bool:
        """Remove a relationship by ID.

        Returns
        -------
        bool
            ``True`` if removed, ``False`` if not found.
        """
        with self._lock:
            rel = self._by_id.pop(relationship_id, None)
            if rel is None:
                return False
            self._by_source[rel.source_id].remove(relationship_id)
            self._by_target[rel.target_id].remove(relationship_id)
            self._by_type[rel.relationship_type.value].remove(relationship_id)
            return True

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------

    def get_relationship(self, relationship_id: str) -> Relationship | None:
        """Return the :class:`Relationship` with *relationship_id*, or ``None``."""
        with self._lock:
            return self._by_id.get(relationship_id)

    def relationships_from(self, source_id: str) -> list[Relationship]:
        """Return all relationships whose source is *source_id*."""
        with self._lock:
            return [self._by_id[rid] for rid in self._by_source.get(source_id, [])]

    def relationships_to(self, target_id: str) -> list[Relationship]:
        """Return all relationships whose target is *target_id*."""
        with self._lock:
            return [self._by_id[rid] for rid in self._by_target.get(target_id, [])]

    def relationships_of_type(self, relationship_type: RelationshipType) -> list[Relationship]:
        """Return all relationships of *relationship_type*."""
        with self._lock:
            return [
                self._by_id[rid]
                for rid in self._by_type.get(relationship_type.value, [])
            ]

    def neighbours(self, node_id: str) -> list[str]:
        """Return IDs of all nodes reachable from *node_id* (outgoing edges)."""
        with self._lock:
            return [
                self._by_id[rid].target_id
                for rid in self._by_source.get(node_id, [])
            ]

    def predecessors(self, node_id: str) -> list[str]:
        """Return IDs of all nodes that point *to* *node_id* (incoming edges)."""
        with self._lock:
            return [
                self._by_id[rid].source_id
                for rid in self._by_target.get(node_id, [])
            ]

    def contradictions_for(self, node_id: str) -> list[Relationship]:
        """Return all CONTRADICTS relationships involving *node_id*."""
        with self._lock:
            result: list[Relationship] = []
            for rid in self._by_source.get(node_id, []):
                rel = self._by_id[rid]
                if rel.relationship_type == RelationshipType.CONTRADICTS:
                    result.append(rel)
            for rid in self._by_target.get(node_id, []):
                rel = self._by_id[rid]
                if rel.relationship_type == RelationshipType.CONTRADICTS:
                    result.append(rel)
            return result

    def supporting_for(self, node_id: str) -> list[Relationship]:
        """Return all SUPPORTS relationships pointing *to* *node_id*."""
        with self._lock:
            return [
                self._by_id[rid]
                for rid in self._by_target.get(node_id, [])
                if self._by_id[rid].relationship_type == RelationshipType.SUPPORTS
            ]

    def all_relationships(self) -> list[Relationship]:
        """Return a snapshot of all relationships."""
        with self._lock:
            return list(self._by_id.values())

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------

    @property
    def node_count(self) -> int:
        """Approximate number of distinct nodes referenced by edges."""
        with self._lock:
            nodes: set[str] = set()
            for rel in self._by_id.values():
                nodes.add(rel.source_id)
                nodes.add(rel.target_id)
            return len(nodes)

    @property
    def edge_count(self) -> int:
        """Number of relationships in the graph."""
        with self._lock:
            return len(self._by_id)

    # ------------------------------------------------------------------
    # Persistence helpers (filesystem-based, no external DB)
    # ------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """Serialise graph to a plain dictionary."""
        with self._lock:
            return {
                "name": self.name,
                "relationships": [r.to_dict() for r in self._by_id.values()],
            }

    def save(self, path: Path) -> None:
        """Write graph to *path* as JSON."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            data = self.to_dict()
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "KnowledgeGraph":
        """Load a graph previously saved by :meth:`save`.

        Raises
        ------
        GraphError
            If the file is missing or cannot be parsed.
        """
        if not path.exists():
            raise GraphError(f"Graph file not found: {path}")
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise GraphError(f"Graph file is not valid JSON: {path}") from exc
        graph = cls(name=data.get("name", "knowledge-graph"))
        for r_dict in data.get("relationships", []):
            rel = Relationship(**r_dict)
            graph.add_relationship(rel)
        return graph

    def __repr__(self) -> str:
        return f"KnowledgeGraph(name={self.name!r}, nodes≈{self.node_count}, edges={self.edge_count})"

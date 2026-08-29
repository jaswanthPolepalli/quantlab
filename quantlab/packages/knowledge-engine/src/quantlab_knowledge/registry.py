"""
quantlab_knowledge.registry
============================
Thread-safe, O(1)-lookup registry for :class:`~quantlab_knowledge.knowledge.KnowledgeObject`.

Design constraints
------------------
* Insertion and lookup are O(1) (dict-backed).
* All mutations acquire a ``threading.RLock``.
* The registry is purely in-memory; callers are responsible for
  persisting state via :meth:`KnowledgeEngine.save`.
"""

from __future__ import annotations

import threading
from typing import Iterator

from quantlab_knowledge.exceptions import DuplicateKnowledgeError, KnowledgeNotFoundError
from quantlab_knowledge.knowledge import KnowledgeObject


class KnowledgeRegistry:
    """Thread-safe O(1) registry of KnowledgeObject instances.

    Raises
    ------
    DuplicateKnowledgeError
        On attempt to register a knowledge_id that already exists.
    KnowledgeNotFoundError
        On attempt to retrieve a knowledge_id that does not exist.
    """

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._store: dict[str, KnowledgeObject] = {}

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------

    def register(self, knowledge: KnowledgeObject) -> None:
        """Register *knowledge*.

        Raises
        ------
        DuplicateKnowledgeError
            If a KnowledgeObject with the same ``knowledge_id`` is already registered.
        """
        with self._lock:
            if knowledge.knowledge_id in self._store:
                raise DuplicateKnowledgeError(knowledge.knowledge_id)
            self._store[knowledge.knowledge_id] = knowledge

    def update(self, knowledge: KnowledgeObject) -> None:
        """Replace the registered entry with *knowledge*.

        Unlike :meth:`register`, this overwrites an existing entry.
        It is the caller's responsibility to preserve immutability
        semantics by only passing freshly-built instances.

        Raises
        ------
        KnowledgeNotFoundError
            If the knowledge_id has never been registered.
        """
        with self._lock:
            if knowledge.knowledge_id not in self._store:
                raise KnowledgeNotFoundError(knowledge.knowledge_id)
            self._store[knowledge.knowledge_id] = knowledge

    def upsert(self, knowledge: KnowledgeObject) -> None:
        """Register or replace *knowledge* (no error on duplicate)."""
        with self._lock:
            self._store[knowledge.knowledge_id] = knowledge

    def remove(self, knowledge_id: str) -> bool:
        """Remove the entry for *knowledge_id*.

        Returns
        -------
        bool
            ``True`` if removed, ``False`` if not found.
        """
        with self._lock:
            return self._store.pop(knowledge_id, None) is not None

    # ------------------------------------------------------------------
    # Lookup – O(1)
    # ------------------------------------------------------------------

    def get(self, knowledge_id: str) -> KnowledgeObject:
        """Return the :class:`KnowledgeObject` for *knowledge_id*.

        Raises
        ------
        KnowledgeNotFoundError
            If not found.
        """
        with self._lock:
            try:
                return self._store[knowledge_id]
            except KeyError:
                raise KnowledgeNotFoundError(knowledge_id)

    def get_or_none(self, knowledge_id: str) -> KnowledgeObject | None:
        """Return the :class:`KnowledgeObject` or ``None``."""
        with self._lock:
            return self._store.get(knowledge_id)

    def contains(self, knowledge_id: str) -> bool:
        """Return True if *knowledge_id* is registered."""
        with self._lock:
            return knowledge_id in self._store

    # ------------------------------------------------------------------
    # Bulk access
    # ------------------------------------------------------------------

    def all(self) -> list[KnowledgeObject]:
        """Return a snapshot list of all registered objects."""
        with self._lock:
            return list(self._store.values())

    def ids(self) -> list[str]:
        """Return a snapshot list of all registered knowledge_ids."""
        with self._lock:
            return list(self._store.keys())

    def clear(self) -> None:
        """Remove all entries (primarily for testing)."""
        with self._lock:
            self._store.clear()

    # ------------------------------------------------------------------
    # Iteration
    # ------------------------------------------------------------------

    def __iter__(self) -> Iterator[KnowledgeObject]:
        with self._lock:
            return iter(list(self._store.values()))

    def __len__(self) -> int:
        with self._lock:
            return len(self._store)

    def __contains__(self, knowledge_id: object) -> bool:
        with self._lock:
            return knowledge_id in self._store

    def __repr__(self) -> str:
        with self._lock:
            return f"KnowledgeRegistry(count={len(self._store)})"

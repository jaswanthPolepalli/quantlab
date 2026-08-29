"""
quantlab_evidence.registry
===========================
In-memory evidence index for O(1) lookups and efficient filtering.

The :class:`EvidenceRegistry` maintains:
* ``_by_id``         – primary index: evidence_id → Evidence
* ``_by_experiment`` – secondary index: experiment_id → [evidence_id, ...]
* ``_by_hypothesis`` – secondary index: hypothesis_id → [evidence_id, ...]
* ``_by_tag``        – secondary index: tag → [evidence_id, ...]
* ``_versions``      – version chain: root_evidence_id → [v1_id, v2_id, ...]

All index mutations are O(1) amortised.  The registry is rebuilt from the
store on initialisation; it is *not* persisted independently.
"""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from quantlab_evidence.evidence import Evidence


class EvidenceRegistry:
    """In-memory index enabling O(1) lookups and efficient secondary queries."""

    def __init__(self) -> None:
        self._by_id: dict[str, "Evidence"] = {}
        self._by_experiment: dict[str, list[str]] = defaultdict(list)
        self._by_hypothesis: dict[str, list[str]] = defaultdict(list)
        self._by_tag: dict[str, list[str]] = defaultdict(list)
        # Maps each evidence_id → the root evidence_id of its version chain
        self._version_chain_root: dict[str, str] = {}
        # Maps root_id → ordered list of evidence_ids (v1 first)
        self._version_chains: dict[str, list[str]] = defaultdict(list)

    # ------------------------------------------------------------------
    # Mutators
    # ------------------------------------------------------------------

    def add(self, evidence: "Evidence") -> None:
        """Index a new evidence record."""
        eid = evidence.evidence_id
        self._by_id[eid] = evidence
        self._by_experiment[evidence.experiment_id].append(eid)
        self._by_hypothesis[evidence.hypothesis_id].append(eid)
        for tag in evidence.tags:
            self._by_tag[tag].append(eid)

        # Build version chain
        if evidence.previous_version_id is None:
            # Root of a new chain
            self._version_chain_root[eid] = eid
            self._version_chains[eid].append(eid)
        else:
            # Link to existing chain
            prev_id = evidence.previous_version_id
            root = self._version_chain_root.get(prev_id, prev_id)
            self._version_chain_root[eid] = root
            self._version_chains[root].append(eid)

    def remove(self, evidence_id: str) -> None:
        """Remove an evidence record from all indexes."""
        evidence = self._by_id.pop(evidence_id, None)
        if evidence is None:
            return
        _remove_from_list(self._by_experiment[evidence.experiment_id], evidence_id)
        _remove_from_list(self._by_hypothesis[evidence.hypothesis_id], evidence_id)
        for tag in evidence.tags:
            _remove_from_list(self._by_tag[tag], evidence_id)

        root = self._version_chain_root.pop(evidence_id, None)
        if root is not None and root in self._version_chains:
            _remove_from_list(self._version_chains[root], evidence_id)

    # ------------------------------------------------------------------
    # Accessors
    # ------------------------------------------------------------------

    def get(self, evidence_id: str) -> "Evidence | None":
        """O(1) lookup by evidence_id."""
        return self._by_id.get(evidence_id)

    def exists(self, evidence_id: str) -> bool:
        """Return True when the evidence_id is in the registry."""
        return evidence_id in self._by_id

    def all(self) -> list["Evidence"]:
        """Return all indexed evidence records (order not guaranteed)."""
        return list(self._by_id.values())

    def by_experiment(self, experiment_id: str) -> list["Evidence"]:
        """Return all evidence for a given experiment_id."""
        ids = self._by_experiment.get(experiment_id, [])
        return [self._by_id[i] for i in ids if i in self._by_id]

    def by_hypothesis(self, hypothesis_id: str) -> list["Evidence"]:
        """Return all evidence for a given hypothesis_id."""
        ids = self._by_hypothesis.get(hypothesis_id, [])
        return [self._by_id[i] for i in ids if i in self._by_id]

    def by_tag(self, tag: str) -> list["Evidence"]:
        """Return all evidence carrying the given tag."""
        ids = self._by_tag.get(tag, [])
        return [self._by_id[i] for i in ids if i in self._by_id]

    def version_chain(self, evidence_id: str) -> list["Evidence"]:
        """Return the complete version chain for an evidence record.

        The chain is ordered from oldest (version 1) to newest.
        """
        root = self._version_chain_root.get(evidence_id, evidence_id)
        chain_ids = self._version_chains.get(root, [evidence_id])
        return [self._by_id[i] for i in chain_ids if i in self._by_id]

    def count(self) -> int:
        """Return total number of indexed evidence records."""
        return len(self._by_id)

    def clear(self) -> None:
        """Remove all index entries."""
        self._by_id.clear()
        self._by_experiment.clear()
        self._by_hypothesis.clear()
        self._by_tag.clear()
        self._version_chain_root.clear()
        self._version_chains.clear()


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _remove_from_list(lst: list[str], value: str) -> None:
    """Remove the first occurrence of *value* from *lst* (in-place)."""
    try:
        lst.remove(value)
    except ValueError:
        pass

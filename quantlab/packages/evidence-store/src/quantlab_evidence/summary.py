"""
quantlab_evidence.summary
==========================
Evidence store summary generation.

:func:`generate_store_summary` produces a lightweight snapshot of the
store's contents in < 50 ms by reading directly from the in-memory
:class:`~quantlab_evidence.registry.EvidenceRegistry`.

No filesystem I/O is performed during summary generation.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from quantlab_evidence.relationships import RelationshipType


@dataclass
class EvidenceStoreSummary:
    """Immutable snapshot of the evidence store's current state.

    Attributes
    ----------
    total_evidence:
        Total number of evidence records in the store.
    total_experiments:
        Number of distinct experiment IDs.
    total_hypotheses:
        Number of distinct hypothesis IDs.
    total_tags:
        Number of distinct tags.
    total_relationships:
        Total number of cross-evidence relationships.
    relationship_counts:
        Breakdown of relationship counts by type.
    versioned_evidence:
        Number of evidence records that are non-root versions (version > 1).
    experiments:
        Mapping of experiment_id → count of evidence records.
    hypotheses:
        Mapping of hypothesis_id → count of evidence records.
    tags:
        Mapping of tag → count of evidence records.
    generated_in_ms:
        Wall-clock time taken to generate this summary (milliseconds).
    """

    total_evidence: int = 0
    total_experiments: int = 0
    total_hypotheses: int = 0
    total_tags: int = 0
    total_relationships: int = 0
    relationship_counts: dict[str, int] = field(default_factory=dict)
    versioned_evidence: int = 0
    experiments: dict[str, int] = field(default_factory=dict)
    hypotheses: dict[str, int] = field(default_factory=dict)
    tags: dict[str, int] = field(default_factory=dict)
    generated_in_ms: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        return {
            "total_evidence": self.total_evidence,
            "total_experiments": self.total_experiments,
            "total_hypotheses": self.total_hypotheses,
            "total_tags": self.total_tags,
            "total_relationships": self.total_relationships,
            "relationship_counts": self.relationship_counts,
            "versioned_evidence": self.versioned_evidence,
            "experiments": self.experiments,
            "hypotheses": self.hypotheses,
            "tags": self.tags,
            "generated_in_ms": self.generated_in_ms,
        }


def generate_store_summary(evidence_list: list[Any]) -> EvidenceStoreSummary:
    """Generate an :class:`EvidenceStoreSummary` from an evidence list.

    Parameters
    ----------
    evidence_list:
        All :class:`~quantlab_evidence.evidence.Evidence` records in the store.
        Typically obtained from :meth:`EvidenceRegistry.all`.

    Returns
    -------
    EvidenceStoreSummary
        Generated in < 50 ms for typical research-scale datasets.
    """
    t0 = time.monotonic()

    experiments: dict[str, int] = {}
    hypotheses: dict[str, int] = {}
    tags: dict[str, int] = {}
    rel_counts: dict[str, int] = {}
    versioned = 0
    total_rels = 0

    for ev in evidence_list:
        experiments[ev.experiment_id] = experiments.get(ev.experiment_id, 0) + 1
        hypotheses[ev.hypothesis_id] = hypotheses.get(ev.hypothesis_id, 0) + 1

        for tag in ev.tags:
            tags[tag] = tags.get(tag, 0) + 1

        if ev.version > 1:
            versioned += 1

        for rel in ev.relationships:
            rt = rel.relationship_type.value
            rel_counts[rt] = rel_counts.get(rt, 0) + 1
            total_rels += 1

    elapsed_ms = (time.monotonic() - t0) * 1000

    return EvidenceStoreSummary(
        total_evidence=len(evidence_list),
        total_experiments=len(experiments),
        total_hypotheses=len(hypotheses),
        total_tags=len(tags),
        total_relationships=total_rels,
        relationship_counts=rel_counts,
        versioned_evidence=versioned,
        experiments=experiments,
        hypotheses=hypotheses,
        tags=tags,
        generated_in_ms=round(elapsed_ms, 3),
    )

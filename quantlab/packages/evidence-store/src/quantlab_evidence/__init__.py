"""
quantlab_evidence
==================
QuantLab Evidence Store – public API surface.

The Evidence Store is an immutable, filesystem-based repository of
research evidence.  Every experiment must produce evidence; that
evidence is permanently preserved, versioned, searchable, and
reproducible.

Quick start
-----------
::

    from quantlab_evidence import Evidence, EvidenceStore
    from kernel.events import EventDispatcher

    dispatcher = EventDispatcher()
    store = EvidenceStore("/tmp/evidence", dispatcher=dispatcher)

    evidence = Evidence(
        experiment_id="exp-001",
        hypothesis_id="hyp-001",
        dataset_version="v1.0",
        configuration_version="cfg-1.0",
        git_commit="abc1234",
        metrics={"sharpe_ratio": 1.42},
        tags=("production", "sma"),
    )

    store.save(evidence)
    loaded = store.load(evidence.evidence_id)
    summary = store.summary()

See ``README.md`` for full documentation.
"""

from __future__ import annotations

from quantlab_evidence.evidence import Evidence
from quantlab_evidence.exceptions import (
    EvidenceAlreadyExistsException,
    EvidenceChecksumException,
    EvidenceImmutabilityException,
    EvidenceNotFoundException,
    EvidenceRelationshipException,
    EvidenceSearchException,
    EvidenceStoreException,
    EvidenceValidationException,
)
from quantlab_evidence.metadata import EnvironmentSnapshot
from quantlab_evidence.query import EvidenceQuery, matches
from quantlab_evidence.registry import EvidenceRegistry
from quantlab_evidence.relationships import EvidenceRelationship, RelationshipType
from quantlab_evidence.search import EvidenceSearchEngine
from quantlab_evidence.store import EvidenceStore
from quantlab_evidence.summary import EvidenceStoreSummary, generate_store_summary
from quantlab_evidence.version import __version__, __version_info__

__all__ = [
    # Core model
    "Evidence",
    # Store
    "EvidenceStore",
    # Registry
    "EvidenceRegistry",
    # Relationships
    "EvidenceRelationship",
    "RelationshipType",
    # Search & query
    "EvidenceQuery",
    "EvidenceSearchEngine",
    "matches",
    # Metadata
    "EnvironmentSnapshot",
    # Summary
    "EvidenceStoreSummary",
    "generate_store_summary",
    # Exceptions
    "EvidenceStoreException",
    "EvidenceNotFoundException",
    "EvidenceAlreadyExistsException",
    "EvidenceImmutabilityException",
    "EvidenceChecksumException",
    "EvidenceValidationException",
    "EvidenceRelationshipException",
    "EvidenceSearchException",
    # Version
    "__version__",
    "__version_info__",
]

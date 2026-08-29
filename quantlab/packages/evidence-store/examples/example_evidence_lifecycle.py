"""
QuantLab Evidence Store – End-to-end lifecycle example.

Demonstrates:
  • Recording initial evidence
  • Versioning (immutable append-only updates)
  • Relationship declaration (supports / contradicts / extends)
  • Structured search and free-text search
  • Store summary generation
  • Lifecycle event subscriptions (evidence.created / updated / deleted)
  • Checksum integrity verification
  • Soft-delete
"""

from __future__ import annotations

import tempfile

from kernel.events import EventDispatcher
from quantlab_evidence import (
    Evidence,
    EvidenceQuery,
    EvidenceRelationship,
    EvidenceStore,
    RelationshipType,
)

# ---------------------------------------------------------------------------
# Set up dispatcher with event logging
# ---------------------------------------------------------------------------
dispatcher = EventDispatcher()

events_received: list[str] = []


def log_event(event) -> None:
    msg = f"  [EVENT] {event.event_type}: evidence_id={event.payload.get('evidence_id', 'n/a')}"
    print(msg)
    events_received.append(event.event_type)


dispatcher.subscribe("evidence.created", log_event)
dispatcher.subscribe("evidence.updated", log_event)
dispatcher.subscribe("evidence.deleted", log_event)

# ---------------------------------------------------------------------------
# Initialise the store in a temp directory
# ---------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as tmpdir:
    store = EvidenceStore(tmpdir, dispatcher=dispatcher)
    print(f"Store initialised at: {tmpdir}")
    print(f"Initial count: {store.count()}\n")

    # -----------------------------------------------------------------------
    # 1. Record baseline evidence
    # -----------------------------------------------------------------------
    print("=== 1. Record Baseline Evidence ===")
    baseline = Evidence(
        experiment_id="sma-crossover-v1",
        hypothesis_id="hyp-sma-outperforms-bh",
        dataset_version="ohlcv-2024-q4",
        configuration_version="cfg-1.0",
        git_commit="a3f8c21",
        parameters={"fast_period": 20, "slow_period": 50},
        metrics={"sharpe_ratio": 1.42, "max_drawdown": -0.083, "win_rate": 0.54},
        artifacts={"backtest_report": "/data/reports/sma_v1.html"},
        tags=("production", "sma", "backtest", "2024-q4"),
        notes="Baseline SMA crossover run on Q4 2024 data.",
    )
    store.save(baseline)
    print(f"Saved: {baseline!r}")
    print(f"Checksum verified: {baseline.verify_checksum()}")
    print(f"Store count: {store.count()}\n")

    # -----------------------------------------------------------------------
    # 2. Second independent experiment
    # -----------------------------------------------------------------------
    print("=== 2. Record Competing Experiment Evidence ===")
    competing = Evidence(
        experiment_id="bh-benchmark-v1",
        hypothesis_id="hyp-sma-outperforms-bh",
        dataset_version="ohlcv-2024-q4",
        configuration_version="cfg-1.0",
        git_commit="a3f8c21",
        parameters={},
        metrics={"sharpe_ratio": 1.01, "max_drawdown": -0.142, "win_rate": 0.52},
        tags=("production", "buy-and-hold", "benchmark", "2024-q4"),
        notes="Buy-and-hold benchmark on same Q4 2024 data.",
    )
    store.save(competing)
    print(f"Saved: {competing!r}")
    print(f"Store count: {store.count()}\n")

    # -----------------------------------------------------------------------
    # 3. Add a relationship: baseline SUPPORTS itself (it outperforms B&H)
    # -----------------------------------------------------------------------
    print("=== 3. Declare Evidence Relationship ===")
    rel = EvidenceRelationship(
        from_evidence_id=baseline.evidence_id,
        to_evidence_id=competing.evidence_id,
        relationship_type=RelationshipType.CONTRADICTS,
        notes="SMA crossover achieves higher Sharpe than B&H benchmark.",
    )
    baseline_with_rel = baseline.with_relationship(rel)
    # baseline_with_rel has a new checksum due to the new relationship
    # We must NOT re-save baseline (would raise EvidenceAlreadyExistsException)
    # Instead create a proper new version
    baseline_v2 = baseline.new_version(
        notes="Added relationship to B&H benchmark.",
    )
    # Add the relationship to v2
    rel_v2 = EvidenceRelationship(
        from_evidence_id=baseline_v2.evidence_id,
        to_evidence_id=competing.evidence_id,
        relationship_type=RelationshipType.CONTRADICTS,
        notes="SMA crossover achieves higher Sharpe than B&H benchmark.",
    )
    baseline_v2_rel = baseline_v2.with_relationship(rel_v2)
    # Save as a new version (triggers evidence.updated event)
    store.save(baseline_v2_rel)
    print(f"Saved v2 with relationship: {baseline_v2_rel!r}")
    print(f"Relationships: {[r.relationship_type for r in baseline_v2_rel.relationships]}\n")

    # -----------------------------------------------------------------------
    # 4. Version chain inspection
    # -----------------------------------------------------------------------
    print("=== 4. Version Chain ===")
    chain = store.version_chain(baseline_v2_rel.evidence_id)
    print(f"Chain length: {len(chain)}")
    for ev in chain:
        print(f"  version={ev.version}, id={ev.evidence_id[:8]}..., notes={ev.notes!r}")
    print()

    # -----------------------------------------------------------------------
    # 5. Search and filter
    # -----------------------------------------------------------------------
    print("=== 5. Search & Filter ===")

    # By experiment
    results = store.list(experiment_id="sma-crossover-v1")
    print(f"By experiment 'sma-crossover-v1': {len(results)} records")

    # By tag
    results = store.list(tag="production")
    print(f"By tag 'production': {len(results)} records")

    # Structured query: all evidence for hypothesis
    results = store.search(EvidenceQuery(hypothesis_id="hyp-sma-outperforms-bh"))
    print(f"Structured query by hypothesis_id: {len(results)} records")

    # Free-text search
    results = store.search(EvidenceQuery(), text="crossover")
    print(f"Free-text search 'crossover': {len(results)} records")

    # Query with min_version
    results = store.search(EvidenceQuery(min_version=2))
    print(f"Query min_version=2: {len(results)} records")

    # Filter convenience method
    results = store.filter(dataset_version="ohlcv-2024-q4")
    print(f"Filter dataset_version=ohlcv-2024-q4: {len(results)} records")
    print()

    # -----------------------------------------------------------------------
    # 6. Summary
    # -----------------------------------------------------------------------
    print("=== 6. Store Summary ===")
    summary = store.summary()
    print(f"Total evidence  : {summary.total_evidence}")
    print(f"Total experiments: {summary.total_experiments}")
    print(f"Total hypotheses : {summary.total_hypotheses}")
    print(f"Total tags       : {summary.total_tags}")
    print(f"Total relationships: {summary.total_relationships}")
    print(f"Versioned records: {summary.versioned_evidence}")
    print(f"Relationship breakdown: {summary.relationship_counts}")
    print(f"Generated in     : {summary.generated_in_ms:.3f} ms")
    print()

    # -----------------------------------------------------------------------
    # 7. Load and verify
    # -----------------------------------------------------------------------
    print("=== 7. Load and Integrity Check ===")
    loaded = store.load(baseline_v2_rel.evidence_id)
    print(f"Loaded: {loaded!r}")
    print(f"Checksum verified: {loaded.verify_checksum()}")
    print()

    # -----------------------------------------------------------------------
    # 8. Soft-delete (baseline v1 – superseded by v2)
    # -----------------------------------------------------------------------
    print("=== 8. Soft-Delete ===")
    store.delete(baseline.evidence_id)
    print(f"Deleted baseline v1: {baseline.evidence_id[:8]}...")
    print(f"Store count after delete: {store.count()}")
    print(f"v1 exists: {store.exists(baseline.evidence_id)}")
    print(f"v2 exists: {store.exists(baseline_v2_rel.evidence_id)}")
    print()

    # -----------------------------------------------------------------------
    # 9. Event summary
    # -----------------------------------------------------------------------
    print("=== 9. Events Received ===")
    from collections import Counter
    event_counts = Counter(events_received)
    for evt, count in sorted(event_counts.items()):
        print(f"  {evt}: {count}")
    print()

print("=== Example complete ===")

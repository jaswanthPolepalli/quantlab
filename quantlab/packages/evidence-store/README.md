# QuantLab Evidence Store

**Milestone M007** — Production-grade immutable research evidence repository.

---

## Purpose

The Evidence Store is the permanent record-keeping layer of the QuantLab research platform.
It is **not** a database — it is an append-only, filesystem-based repository that ensures
every experiment's evidence is:

- **Permanently preserved** — files are never overwritten.
- **Versioned** — updates create new evidence records with explicit lineage.
- **Reproducible** — every field that affects reproducibility is captured at creation time.
- **Searchable** — structured and free-text search without any query engine.
- **Auditable** — SHA-256 checksums detect tampered records.
- **Event-driven** — lifecycle events integrate with the QuantLab kernel event bus.

---

## Architecture

```
EvidenceStore (store.py)
├── Filesystem layout
│   └── <root>/<evidence_id>/
│       ├── evidence.json      ← canonical immutable record
│       ├── .meta.json         ← store metadata (stored_at, checksum, etc.)
│       └── .deleted           ← soft-delete marker (optional)
│
├── EvidenceRegistry (registry.py)
│   ├── _by_id              O(1) primary index
│   ├── _by_experiment      secondary index
│   ├── _by_hypothesis      secondary index
│   ├── _by_tag             secondary index
│   └── _version_chains     version history index
│
├── EvidenceSearchEngine (search.py)
│   ├── Structured query    via EvidenceQuery
│   └── Free-text search    substring across notes, tags, IDs
│
└── Event Publishing (kernel.events)
    ├── evidence.created
    ├── evidence.updated
    └── evidence.deleted
```

### Data Flow

```
Researcher code
    │
    ▼
Evidence(...)           ← immutable Pydantic model, auto-checksum
    │
    ▼
EvidenceStore.save()
    ├── Writes <evidence_id>/evidence.json  (atomic rename)
    ├── Writes <evidence_id>/.meta.json
    ├── Updates EvidenceRegistry (O(1))
    └── Publishes evidence.created / evidence.updated event
```

---

## Evidence Model

| Field | Type | Description |
|---|---|---|
| `evidence_id` | `str` (UUID) | Globally unique identifier |
| `experiment_id` | `str` | Producing experiment |
| `hypothesis_id` | `str` | Hypothesis being tested |
| `created_at` | `datetime` (UTC) | Creation timestamp |
| `dataset_version` | `str` | Pinned dataset version |
| `feature_versions` | `dict[str, str]` | Feature → version mapping |
| `configuration_version` | `str` | Config snapshot version |
| `git_commit` | `str` | Codebase commit hash |
| `parameters` | `dict[str, Any]` | Experiment parameters |
| `metrics` | `dict[str, float]` | Named numeric outcomes |
| `artifacts` | `dict[str, str]` | Artifact name → path/URI |
| `notes` | `str` | Researcher notes |
| `tags` | `tuple[str, ...]` | Searchable labels |
| `relationships` | `tuple[EvidenceRelationship, ...]` | Typed edges to other evidence |
| `environment` | `EnvironmentSnapshot` | Runtime environment at record time |
| `version` | `int` | Monotonic version counter |
| `previous_version_id` | `str \| None` | Backlink to prior version |
| `checksum` | `str` | SHA-256 digest of canonical content |

---

## Immutability Model

Evidence records are **frozen** Pydantic models — fields cannot be mutated after creation.

```
Version 1  ──────────────────────────────────────────────┐
  evidence_id = "e1"                                      │
  version = 1                                             │
  previous_version_id = None                              │
                                                          │ version chain
Version 2  (created by e1.new_version())                  │
  evidence_id = "e2"                                      │
  version = 2                                             │
  previous_version_id = "e1"  ◄───────────────────────── ┘

Both versions are independently stored and queryable.
Previous versions are NEVER deleted or overwritten.
```

### Key operations

```python
# Create initial evidence
ev1 = Evidence(experiment_id="exp-1", ..., metrics={"sharpe": 1.2})
store.save(ev1)

# Record a new version (original is unchanged)
ev2 = ev1.new_version(metrics={"sharpe": 1.5}, notes="rerun with bug fix")
store.save(ev2)

# Retrieve the full version chain
chain = store.version_chain(ev2.evidence_id)
# → [ev1, ev2]
```

---

## Relationship Model

Evidence records can be linked with typed directed relationships:

| Type | Meaning |
|---|---|
| `supports` | This evidence supports another conclusion |
| `contradicts` | This evidence contradicts another |
| `extends` | This evidence extends / builds upon another |
| `duplicates` | This evidence is a duplicate of another |
| `derived_from` | This evidence was derived from another |

```python
from quantlab_evidence import EvidenceRelationship, RelationshipType

rel = EvidenceRelationship(
    from_evidence_id=ev_a.evidence_id,
    to_evidence_id=ev_b.evidence_id,
    relationship_type=RelationshipType.SUPPORTS,
    notes="Same direction of effect observed",
)
ev_a_with_rel = ev_a.with_relationship(rel)
store.save(ev_a_with_rel)
```

---

## Usage Examples

### Basic record and retrieve

```python
from quantlab_evidence import Evidence, EvidenceStore
from kernel.events import EventDispatcher

dispatcher = EventDispatcher()
store = EvidenceStore("/var/quantlab/evidence", dispatcher=dispatcher)

evidence = Evidence(
    experiment_id="sma-crossover-v1",
    hypothesis_id="hyp-sma-outperforms-bh",
    dataset_version="ohlcv-2024-q4",
    configuration_version="cfg-1.0",
    git_commit="a3f8c21",
    parameters={"fast_period": 20, "slow_period": 50},
    metrics={"sharpe_ratio": 1.42, "max_drawdown": -0.083},
    tags=("production", "sma", "backtest"),
    notes="Baseline SMA crossover run on Q4 2024 data.",
)
store.save(evidence)

# Load
loaded = store.load(evidence.evidence_id)
assert loaded.verify_checksum()
```

### Versioned update

```python
# Fix a bug and re-record
ev_v2 = evidence.new_version(
    metrics={"sharpe_ratio": 1.51, "max_drawdown": -0.071},
    notes="Bug fix: corrected commission calculation.",
)
store.save(ev_v2)

chain = store.version_chain(ev_v2.evidence_id)
print(f"Version history: {[e.version for e in chain]}")  # [1, 2]
```

### Search and filter

```python
from quantlab_evidence import EvidenceQuery

# Structured query
results = store.search(
    EvidenceQuery(
        hypothesis_id="hyp-sma-outperforms-bh",
        tags=["production"],
        min_version=1,
    )
)

# Free-text + structured
results = store.search(EvidenceQuery(experiment_id="sma-crossover-v1"), text="bug fix")

# Convenience filter
results = store.filter(dataset_version="ohlcv-2024-q4")
```

### Summary

```python
summary = store.summary()
print(f"Total evidence: {summary.total_evidence}")
print(f"Experiments covered: {summary.total_experiments}")
print(f"Tags in use: {summary.tags}")
print(f"Generated in {summary.generated_in_ms:.1f} ms")
```

### Lifecycle events

```python
def on_evidence_created(event):
    print(f"New evidence: {event.payload['evidence_id']}")

dispatcher.subscribe("evidence.created", on_evidence_created)
dispatcher.subscribe("evidence.updated", lambda e: print("Updated:", e.payload))
dispatcher.subscribe("evidence.deleted", lambda e: print("Deleted:", e.payload))
```

---

## Future Knowledge Graph Integration

The relationship model is designed as a thin, filesystem-native precursor to a
full Knowledge Graph layer.  The migration path:

1. **Current** — relationships stored in `evidence.json` as typed directed edges.
2. **Phase 2** — extract edge list into a separate `relationships.jsonl` index file
   per experiment, enabling faster graph traversal without changing the evidence model.
3. **Phase 3** — import edge list into a property graph (e.g. Neo4j, Memgraph) for
   multi-hop traversal, pattern matching, and automated contradiction detection.
4. **Phase 4** — real-time graph update via kernel event subscriptions
   (`evidence.created`, `evidence.updated`).

The `EvidenceRelationship` model and `RelationshipType` enum are the stable
interface — consumers can adopt the graph layer transparently.

---

## Package Layout

```
packages/evidence-store/
├── src/quantlab_evidence/
│   ├── __init__.py        Public API surface
│   ├── evidence.py        Evidence domain model + checksum
│   ├── store.py           EvidenceStore (filesystem backend)
│   ├── registry.py        In-memory index (O(1) lookups)
│   ├── metadata.py        EnvironmentSnapshot
│   ├── relationships.py   EvidenceRelationship + RelationshipType
│   ├── search.py          EvidenceSearchEngine
│   ├── query.py           EvidenceQuery (declarative filter)
│   ├── exceptions.py      Exception hierarchy
│   ├── summary.py         EvidenceStoreSummary generation
│   └── version.py         Package version
├── tests/
│   ├── conftest.py
│   ├── test_evidence.py
│   ├── test_store.py
│   ├── test_registry.py
│   ├── test_search.py
│   ├── test_query.py
│   ├── test_summary.py
│   ├── test_relationships.py
│   ├── test_metadata.py
│   ├── test_exceptions.py
│   └── test_public_api.py
├── pyproject.toml
└── README.md
```

---

## Performance Characteristics

| Operation | Complexity | Notes |
|---|---|---|
| `store.save()` | O(1) amortised | Atomic file write + registry update |
| `store.load()` | O(1) | Registry hit; disk read only on cold miss |
| `store.exists()` | O(1) | Registry check |
| `store.list(experiment_id=...)` | O(k) | k = results for that experiment |
| `store.search()` | O(n) | Full scan; acceptable at research scale |
| `store.summary()` | O(n), < 50 ms | Pure in-memory iteration |

---

*QuantLab Engineering — Milestone M007*

# quantlab-knowledge-engine

**M010 – QuantLab Knowledge Engine**

Transforms research artifacts (hypotheses, experiments, evidence, validation results) into persistent institutional knowledge with:

- **Knowledge Graph** – directed relationships (`supports`, `contradicts`, `extends`, `duplicates`, `derived_from`)
- **Confidence History** – append-only, never overwritten
- **Research Timeline** – chronological lifecycle: `ResearchQuestion → Experiment → Evidence → Validation → KnowledgeUpdate`
- **Deterministic Recommendations** – pure rule-based, no AI/ML
- **Thread-safe Registry** – O(1) lookup
- **Search** – by topic, hypothesis, experiment, evidence, validation, tags, date range, relationship
- **Kernel Events** – `knowledge.created`, `knowledge.updated`, `knowledge.relationship_added`
- **Filesystem persistence** – no external database

---

## Package Structure

```
src/quantlab_knowledge/
├── __init__.py          # Public API
├── knowledge.py         # KnowledgeObject (immutable, Pydantic)
├── knowledge_engine.py  # KnowledgeEngine orchestrator
├── graph.py             # KnowledgeGraph (directed edge index)
├── relationships.py     # Relationship model + RelationshipType enum
├── timeline.py          # ResearchTimeline (append-only)
├── confidence.py        # ConfidenceHistory + ConfidenceEntry
├── recommendations.py   # Deterministic rule engine
├── search.py            # SearchQuery + search()
├── registry.py          # KnowledgeRegistry (thread-safe, O(1))
├── summary.py           # KnowledgeSummary, KnowledgeObjectSummary
├── exceptions.py        # Domain exceptions
└── version.py           # __version__
```

---

## Quick Start

```python
from pathlib import Path
from quantlab_knowledge import KnowledgeEngine, SearchQuery, RelationshipType, Relationship

# Initialise engine
engine = KnowledgeEngine(data_dir=Path("/tmp/knowledge"))

# Create knowledge
k = engine.create_knowledge(
    "SMA Crossover Alpha",
    hypothesis_ids=("hyp-001",),
    initial_confidence=0.6,
    confidence_reason="Initial hypothesis review.",
    tags=("sma", "alpha"),
)

# Record experiment and evidence
engine.record_experiment(k.knowledge_id, "exp-001")
k = engine.attach_supporting_evidence(
    k.knowledge_id, "ev-001", confidence=0.75
)

# Add a graph relationship
engine.add_relationship(Relationship(
    source_id="ev-001",
    target_id=k.knowledge_id,
    relationship_type=RelationshipType.SUPPORTS,
))

# Search
results = engine.search(SearchQuery(topic="sma", min_confidence=0.5))

# Summary
print(engine.summary().to_dict())

# Persist
engine.save()
```

---

## Events

| Event Type                    | When emitted                        |
|-------------------------------|-------------------------------------|
| `knowledge.created`           | New KnowledgeObject registered      |
| `knowledge.updated`           | KnowledgeObject mutated             |
| `knowledge.relationship_added`| Edge added to the Knowledge Graph   |

---

## Recommendations (Deterministic Rules)

| Recommendation                      | Trigger condition                              |
|-------------------------------------|------------------------------------------------|
| No evidence linked …                | `evidence_ids` is empty                        |
| No experiments linked …             | `experiment_ids` is empty                      |
| No validation linked …              | `validation_ids` count < 1                     |
| Contradictory evidence exists.      | `contradicting_evidence` not empty             |
| Confidence is low …                 | `current_confidence < 0.4`                     |
| Increase sample size.               | `0 < len(evidence_ids) < 3`                    |
| Repeat with larger dataset.         | Evidence present but no supporting evidence    |
| Run in bearish regime.              | Experiments exist but no regime tags           |
| More validation required.           | ≥3 evidence but < 2 validations                |
| Knowledge is well-supported …       | `confidence ≥ 0.85`, no contradictions, ≥1 val |

---

## Installation

```bash
pip install -e "packages/knowledge-engine[dev]"
```

## Testing

```bash
cd packages/knowledge-engine
pytest --cov=quantlab_knowledge --cov-fail-under=95
```

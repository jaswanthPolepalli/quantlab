"""
Example: Full Knowledge Engine lifecycle.

Demonstrates:
- Creating knowledge objects
- Attaching evidence (supporting + contradicting)
- Recording experiments and validations
- Building the knowledge graph
- Searching
- Confidence history (append-only)
- Deterministic recommendations
- Events (kernel dispatcher)
- Persistence (save / load)
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from kernel.events import EventDispatcher

from quantlab_knowledge import (
    KnowledgeEngine,
    Relationship,
    RelationshipType,
    SearchQuery,
)


def main() -> None:
    # ------------------------------------------------------------------ #
    # 1. Initialise engine with a temp directory and event dispatcher      #
    # ------------------------------------------------------------------ #
    with tempfile.TemporaryDirectory() as tmp:
        data_dir = Path(tmp) / "knowledge"

        received_events: list[str] = []
        dispatcher = EventDispatcher()
        dispatcher.subscribe("knowledge.*", lambda e: received_events.append(e.event_type))

        engine = KnowledgeEngine(data_dir=data_dir, dispatcher=dispatcher)
        print(f"Engine initialised: {engine}")

        # ------------------------------------------------------------------ #
        # 2. Create knowledge objects                                          #
        # ------------------------------------------------------------------ #
        k_sma = engine.create_knowledge(
            "SMA Crossover Alpha",
            hypothesis_ids=("hyp-001",),
            tags=("sma", "alpha"),
            initial_confidence=0.55,
            confidence_reason="Initial hypothesis – prior research.",
        )
        print(f"\nCreated: {k_sma}")
        print(f"  Current confidence : {k_sma.current_confidence:.2f}")
        print(f"  Recommendations    : {k_sma.recommendations}")

        k_rsi = engine.create_knowledge(
            "RSI Divergence Signal",
            tags=("rsi", "divergence"),
        )
        print(f"Created: {k_rsi}")

        # ------------------------------------------------------------------ #
        # 3. Record experiments                                                #
        # ------------------------------------------------------------------ #
        k_sma = engine.record_experiment(k_sma.knowledge_id, "exp-sma-001")
        print(f"\nAfter recording experiment: experiments={k_sma.experiment_ids}")

        # ------------------------------------------------------------------ #
        # 4. Attach evidence                                                   #
        # ------------------------------------------------------------------ #
        k_sma = engine.attach_supporting_evidence(
            k_sma.knowledge_id,
            "ev-001",
            confidence=0.68,
            confidence_reason="Backtest on 2020-2023 bull market.",
        )
        k_sma = engine.attach_supporting_evidence(k_sma.knowledge_id, "ev-002")
        k_sma = engine.attach_supporting_evidence(k_sma.knowledge_id, "ev-003")
        k_sma = engine.attach_contradicting_evidence(
            k_sma.knowledge_id,
            "ev-contra-001",
            confidence=0.45,
            confidence_reason="Failed in 2022 bear market.",
        )

        print(f"\nSupporting evidence  : {k_sma.supporting_evidence}")
        print(f"Contradicting evidence: {k_sma.contradicting_evidence}")
        print(f"Has contradictions   : {k_sma.has_contradictions}")
        print(f"Current confidence   : {k_sma.current_confidence:.2f}")
        print(f"Confidence history entries: {len(k_sma.confidence_history)}")
        for entry in k_sma.confidence_history.entries:
            print(f"  [{entry.recorded_at.isoformat()[:19]}] {entry.value:.2f} – {entry.reason}")

        # ------------------------------------------------------------------ #
        # 5. Record validation                                                 #
        # ------------------------------------------------------------------ #
        k_sma = engine.record_validation(k_sma.knowledge_id, "val-001")
        print(f"\nValidations: {k_sma.validation_ids}")
        print(f"Recommendations after validation: {k_sma.recommendations}")

        # ------------------------------------------------------------------ #
        # 6. Build the Knowledge Graph                                         #
        # ------------------------------------------------------------------ #
        engine.add_relationship(
            Relationship(
                source_id="ev-001",
                target_id=k_sma.knowledge_id,
                relationship_type=RelationshipType.SUPPORTS,
                confidence=0.9,
                notes="Strong backtest correlation.",
            )
        )
        engine.add_relationship(
            Relationship(
                source_id="ev-contra-001",
                target_id=k_sma.knowledge_id,
                relationship_type=RelationshipType.CONTRADICTS,
                confidence=0.7,
                notes="Bear market underperformance.",
            )
        )
        engine.add_relationship(
            Relationship(
                source_id=k_sma.knowledge_id,
                target_id=k_rsi.knowledge_id,
                relationship_type=RelationshipType.EXTENDS,
                notes="SMA crossover extends RSI divergence.",
            )
        )

        print(f"\nGraph edges: {engine.graph.edge_count}")
        print(f"Contradictions for SMA: {[r.relationship_type for r in engine.graph.contradictions_for(k_sma.knowledge_id)]}")

        # ------------------------------------------------------------------ #
        # 7. Timeline                                                          #
        # ------------------------------------------------------------------ #
        phases = engine.timeline.phases_for(k_sma.knowledge_id)
        print(f"\nTimeline phases for SMA: {[p.value for p in phases]}")

        # ------------------------------------------------------------------ #
        # 8. Search                                                            #
        # ------------------------------------------------------------------ #
        results = engine.search(SearchQuery(topic="sma", min_confidence=0.4))
        print(f"\nSearch 'sma' ≥ 0.4 confidence → {len(results)} result(s)")

        results_tag = engine.search(SearchQuery(tags=("rsi",)))
        print(f"Search tag='rsi' → {len(results_tag)} result(s)")

        # ------------------------------------------------------------------ #
        # 9. Summary                                                           #
        # ------------------------------------------------------------------ #
        summary = engine.summary()
        print(f"\nEngine summary:")
        for k, v in summary.to_dict().items():
            print(f"  {k}: {v}")

        # ------------------------------------------------------------------ #
        # 10. Events received                                                  #
        # ------------------------------------------------------------------ #
        print(f"\nEvents received ({len(received_events)}): {received_events}")

        # ------------------------------------------------------------------ #
        # 11. Persist and reload                                               #
        # ------------------------------------------------------------------ #
        engine.save()
        print(f"\nState saved to: {data_dir}")

        engine2 = KnowledgeEngine(data_dir=data_dir)
        engine2.load()
        k_loaded = engine2.get(k_sma.knowledge_id)
        print(f"Loaded: {k_loaded}")
        print(f"  Confidence: {k_loaded.current_confidence:.2f}")
        print(f"  History entries: {len(k_loaded.confidence_history)}")
        assert k_loaded.topic == k_sma.topic
        assert k_loaded.current_confidence == k_sma.current_confidence
        print("\n✓ Round-trip persistence verified.")


if __name__ == "__main__":
    main()

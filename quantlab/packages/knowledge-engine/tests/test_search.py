"""Tests for quantlab_knowledge.search."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from quantlab_knowledge.exceptions import SearchError
from quantlab_knowledge.graph import KnowledgeGraph
from quantlab_knowledge.knowledge import KnowledgeObject
from quantlab_knowledge.relationships import Relationship, RelationshipType
from quantlab_knowledge.search import SearchQuery, search


def make_k(
    topic: str = "Alpha",
    tags: tuple[str, ...] = (),
    hypothesis_ids: tuple[str, ...] = (),
    experiment_ids: tuple[str, ...] = (),
    evidence_ids: tuple[str, ...] = (),
    validation_ids: tuple[str, ...] = (),
) -> KnowledgeObject:
    return KnowledgeObject(
        topic=topic,
        tags=tags,
        hypothesis_ids=hypothesis_ids,
        experiment_ids=experiment_ids,
        evidence_ids=evidence_ids,
        validation_ids=validation_ids,
    )


class TestSearchByTopic:
    def test_match_topic_substring(self):
        ks = [make_k("SMA Crossover"), make_k("RSI Divergence")]
        results = search(ks, SearchQuery(topic="sma"))
        assert len(results) == 1
        assert results[0].topic == "SMA Crossover"

    def test_case_insensitive(self):
        ks = [make_k("Alpha Signal")]
        results = search(ks, SearchQuery(topic="ALPHA"))
        assert len(results) == 1

    def test_no_match(self):
        ks = [make_k("Beta")]
        results = search(ks, SearchQuery(topic="alpha"))
        assert results == []

    def test_empty_query_returns_all(self):
        ks = [make_k("A"), make_k("B"), make_k("C")]
        results = search(ks, SearchQuery())
        assert len(results) == 3


class TestSearchByIds:
    def test_by_hypothesis_id(self):
        ks = [
            make_k("A", hypothesis_ids=("hyp-1",)),
            make_k("B", hypothesis_ids=("hyp-2",)),
        ]
        results = search(ks, SearchQuery(hypothesis_id="hyp-1"))
        assert len(results) == 1
        assert results[0].topic == "A"

    def test_by_experiment_id(self):
        ks = [
            make_k("A", experiment_ids=("exp-1",)),
            make_k("B"),
        ]
        results = search(ks, SearchQuery(experiment_id="exp-1"))
        assert len(results) == 1

    def test_by_evidence_id(self):
        ks = [
            make_k("A", evidence_ids=("ev-1",)),
            make_k("B"),
        ]
        results = search(ks, SearchQuery(evidence_id="ev-1"))
        assert len(results) == 1

    def test_by_validation_id(self):
        ks = [
            make_k("A", validation_ids=("val-1",)),
            make_k("B"),
        ]
        results = search(ks, SearchQuery(validation_id="val-1"))
        assert len(results) == 1


class TestSearchByTags:
    def test_all_tags_must_match(self):
        ks = [
            make_k("A", tags=("sma", "bullish")),
            make_k("B", tags=("sma",)),
        ]
        results = search(ks, SearchQuery(tags=("sma", "bullish")))
        assert len(results) == 1
        assert results[0].topic == "A"

    def test_any_tag_match(self):
        ks = [
            make_k("A", tags=("sma",)),
            make_k("B", tags=("rsi",)),
            make_k("C", tags=("macd",)),
        ]
        results = search(ks, SearchQuery(tags=("sma", "rsi"), tags_match_all=False))
        assert len(results) == 2

    def test_tag_case_insensitive(self):
        ks = [make_k("A", tags=("SMA",))]
        results = search(ks, SearchQuery(tags=("sma",)))
        assert len(results) == 1

    def test_no_tags_matches_all(self):
        ks = [make_k("A"), make_k("B")]
        results = search(ks, SearchQuery(tags=()))
        assert len(results) == 2


class TestSearchByDate:
    def test_created_after(self):
        now = datetime.now(tz=UTC)
        ks = [make_k("A")]
        results = search(ks, SearchQuery(created_after=now + timedelta(hours=1)))
        assert results == []

    def test_created_before(self):
        ks = [make_k("A")]
        results = search(ks, SearchQuery(created_before=datetime.now(tz=UTC) + timedelta(hours=1)))
        assert len(results) == 1

    def test_created_before_excludes(self):
        """Objects created after the upper bound must be excluded."""
        ks = [make_k("A")]
        results = search(ks, SearchQuery(created_before=datetime.now(tz=UTC) - timedelta(hours=1)))
        assert results == []

    def test_updated_after_filter(self):
        k = make_k("A")
        k2 = k.add_tag("x")  # updated_at refreshed
        results = search(
            [k, k2],
            SearchQuery(updated_after=datetime.now(tz=UTC) - timedelta(seconds=1)),
        )
        assert len(results) == 2

    def test_updated_before_matches(self):
        """Objects updated before the bound should be included."""
        k = make_k("A")
        results = search(
            [k],
            SearchQuery(updated_before=datetime.now(tz=UTC) + timedelta(hours=1)),
        )
        assert len(results) == 1

    def test_updated_before_excludes(self):
        """Objects updated after the bound should be excluded."""
        k = make_k("A")
        results = search(
            [k],
            SearchQuery(updated_before=datetime.now(tz=UTC) - timedelta(hours=1)),
        )
        assert results == []

    def test_updated_after_excludes(self):
        """Objects updated before the lower bound should be excluded."""
        from datetime import timezone
        future = datetime.now(tz=UTC) + timedelta(hours=2)
        k = make_k("A")
        results = search(
            [k],
            SearchQuery(updated_after=future),
        )
        assert results == []


class TestSearchByConfidence:
    def test_min_confidence(self):
        k_low = make_k("Low")
        k_high = make_k("High")
        k_low = k_low.update_confidence(0.3, "low")
        k_high = k_high.update_confidence(0.9, "high")
        results = search([k_low, k_high], SearchQuery(min_confidence=0.5))
        assert len(results) == 1
        assert results[0].topic == "High"

    def test_max_confidence(self):
        k_low = make_k("Low").update_confidence(0.3, "low")
        k_high = make_k("High").update_confidence(0.9, "high")
        results = search([k_low, k_high], SearchQuery(max_confidence=0.5))
        assert len(results) == 1
        assert results[0].topic == "Low"


class TestSearchByRelationship:
    def test_relationship_type_filter_no_graph_matches_all(self):
        """When relationship_type is set but graph=None, all objects pass (no graph to filter by)."""
        k1 = make_k("A")
        k2 = make_k("B")
        results = search(
            [k1, k2],
            SearchQuery(relationship_type=RelationshipType.SUPPORTS),
            graph=None,
        )
        # graph is None → relationship predicate skipped → both match
        assert len(results) == 2

    def test_relationship_type_with_node_id_no_graph_matches_all(self):
        """relationship_node_id with graph=None still skips predicate — all pass."""
        k1 = make_k("A")
        results = search(
            [k1],
            SearchQuery(
                relationship_type=RelationshipType.SUPPORTS,
                relationship_node_id="ev-1",
            ),
            graph=None,
        )
        assert len(results) == 1

    def test_relationship_type_filter(self):
        g = KnowledgeGraph()
        k1 = make_k("A")
        k2 = make_k("B")
        rel = Relationship(
            source_id=k1.knowledge_id,
            target_id="ev-1",
            relationship_type=RelationshipType.SUPPORTS,
        )
        g.add_relationship(rel)
        results = search(
            [k1, k2],
            SearchQuery(relationship_type=RelationshipType.SUPPORTS),
            graph=g,
        )
        assert len(results) == 1
        assert results[0].knowledge_id == k1.knowledge_id

    def test_relationship_type_with_node_id(self):
        g = KnowledgeGraph()
        k1 = make_k("A")
        rel = Relationship(
            source_id=k1.knowledge_id,
            target_id="ev-1",
            relationship_type=RelationshipType.SUPPORTS,
        )
        g.add_relationship(rel)
        # Correct node
        results = search(
            [k1],
            SearchQuery(
                relationship_type=RelationshipType.SUPPORTS,
                relationship_node_id="ev-1",
            ),
            graph=g,
        )
        assert len(results) == 1
        # Wrong node
        results2 = search(
            [k1],
            SearchQuery(
                relationship_type=RelationshipType.SUPPORTS,
                relationship_node_id="ev-9999",
            ),
            graph=g,
        )
        assert results2 == []


class TestSearchPagination:
    def test_limit(self):
        ks = [make_k(f"Topic {i}") for i in range(10)]
        results = search(ks, SearchQuery(), limit=3)
        assert len(results) == 3

    def test_offset(self):
        ks = [make_k(f"Topic {i}") for i in range(5)]
        results = search(ks, SearchQuery(), offset=3)
        assert len(results) == 2

    def test_limit_and_offset(self):
        ks = [make_k(f"Topic {i}") for i in range(10)]
        results = search(ks, SearchQuery(), offset=2, limit=3)
        assert len(results) == 3

    def test_invalid_offset(self):
        with pytest.raises(SearchError):
            search([], SearchQuery(), offset=-1)

    def test_invalid_limit(self):
        with pytest.raises(SearchError):
            search([], SearchQuery(), limit=0)

    def test_negative_limit(self):
        with pytest.raises(SearchError):
            search([], SearchQuery(), limit=-1)

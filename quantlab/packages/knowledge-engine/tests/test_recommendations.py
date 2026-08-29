"""Tests for quantlab_knowledge.recommendations."""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from quantlab_knowledge.knowledge import KnowledgeObject
from quantlab_knowledge.recommendations import (
    CONFIDENCE_HIGH_THRESHOLD,
    CONFIDENCE_LOW_THRESHOLD,
    MIN_EVIDENCE_COUNT,
    MIN_VALIDATION_COUNT,
    REC_CONTRADICTORY_EVIDENCE,
    REC_HIGH_CONFIDENCE_STABLE,
    REC_INCREASE_SAMPLE_SIZE,
    REC_LOW_CONFIDENCE,
    REC_MORE_VALIDATION_REQUIRED,
    REC_NO_EVIDENCE,
    REC_NO_EXPERIMENTS,
    REC_NO_VALIDATION,
    REC_REPEAT_LARGER_DATASET,
    REC_RUN_BEARISH_REGIME,
    DEFAULT_RULES,
    generate_recommendations,
)


def _fresh(topic: str = "Test") -> KnowledgeObject:
    return KnowledgeObject(topic=topic)


class TestGenerateRecommendationsBasicRules:
    def test_no_evidence_fires(self):
        k = _fresh()
        recs = generate_recommendations(k)
        assert REC_NO_EVIDENCE in recs

    def test_no_experiments_fires(self):
        k = _fresh()
        recs = generate_recommendations(k)
        assert REC_NO_EXPERIMENTS in recs

    def test_no_validation_fires(self):
        k = _fresh()
        recs = generate_recommendations(k)
        assert REC_NO_VALIDATION in recs

    def test_contradictory_evidence_fires(self):
        k = _fresh()
        k = k.add_contradicting_evidence("ev-bad")
        recs = generate_recommendations(k)
        assert REC_CONTRADICTORY_EVIDENCE in recs

    def test_low_confidence_fires(self):
        k = _fresh()
        k = k.update_confidence(0.2, "low")
        recs = generate_recommendations(k)
        assert REC_LOW_CONFIDENCE in recs

    def test_low_confidence_not_fires_when_no_history(self):
        k = _fresh()  # no confidence entries
        recs = generate_recommendations(k)
        assert REC_LOW_CONFIDENCE not in recs

    def test_insufficient_evidence_fires(self):
        k = _fresh()
        k = k.add_evidence("ev-1")
        recs = generate_recommendations(k)
        assert REC_INCREASE_SAMPLE_SIZE in recs

    def test_repeat_larger_dataset_fires(self):
        k = _fresh()
        k = k.add_evidence("ev-1").add_evidence("ev-2").add_evidence("ev-3")
        # no supporting evidence => repeat
        recs = generate_recommendations(k)
        assert REC_REPEAT_LARGER_DATASET in recs

    def test_repeat_larger_dataset_not_fires_with_support(self):
        k = _fresh()
        k = k.add_supporting_evidence("ev-1")
        recs = generate_recommendations(k)
        assert REC_REPEAT_LARGER_DATASET not in recs

    def test_run_bearish_regime_fires(self):
        k = _fresh()
        k = k.add_experiment("exp-1")
        recs = generate_recommendations(k)
        assert REC_RUN_BEARISH_REGIME in recs

    def test_run_bearish_regime_not_fires_with_regime_tag(self):
        k = _fresh()
        k = k.add_experiment("exp-1").add_tag("bearish")
        recs = generate_recommendations(k)
        assert REC_RUN_BEARISH_REGIME not in recs

    def test_more_validation_fires(self):
        k = _fresh()
        for i in range(MIN_EVIDENCE_COUNT):
            k = k.add_evidence(f"ev-{i}")
        k = k.add_validation("val-1")
        recs = generate_recommendations(k)
        assert REC_MORE_VALIDATION_REQUIRED in recs

    def test_high_confidence_stable_fires(self):
        k = _fresh()
        k = k.update_confidence(CONFIDENCE_HIGH_THRESHOLD, "high")
        k = k.add_validation("val-1")
        recs = generate_recommendations(k)
        assert REC_HIGH_CONFIDENCE_STABLE in recs

    def test_high_confidence_stable_not_fires_with_contradictions(self):
        k = _fresh()
        k = k.update_confidence(CONFIDENCE_HIGH_THRESHOLD, "high")
        k = k.add_validation("val-1")
        k = k.add_contradicting_evidence("ev-bad")
        recs = generate_recommendations(k)
        assert REC_HIGH_CONFIDENCE_STABLE not in recs


class TestGenerateRecommendationsDeterminism:
    def test_same_input_same_output(self):
        k = _fresh()
        assert generate_recommendations(k) == generate_recommendations(k)

    def test_no_duplicates(self):
        k = _fresh()
        recs = generate_recommendations(k)
        assert len(recs) == len(set(recs))

    def test_result_is_tuple(self):
        k = _fresh()
        assert isinstance(generate_recommendations(k), tuple)


class TestCustomRules:
    def test_custom_rule_set(self):
        from quantlab_knowledge.recommendations import RecommendationRule

        @dataclass(frozen=True)
        class AlwaysFire(RecommendationRule):
            name: str = "always"
            recommendation: str = "Always do this."
            priority: int = 1

            def applies(self, knowledge: KnowledgeObject) -> bool:
                return True

        k = _fresh()
        recs = generate_recommendations(k, rules=[AlwaysFire()])
        assert "Always do this." in recs

    def test_custom_rule_no_duplicates(self):
        from quantlab_knowledge.recommendations import RecommendationRule

        @dataclass(frozen=True)
        class AlwaysFire(RecommendationRule):
            name: str = "always"
            recommendation: str = "Dup rec."
            priority: int = 1

            def applies(self, knowledge: KnowledgeObject) -> bool:
                return True

        # Two rules with the same recommendation
        k = _fresh()
        recs = generate_recommendations(k, rules=[AlwaysFire(), AlwaysFire()])
        assert recs.count("Dup rec.") == 1


class TestDefaultRuleSet:
    def test_default_rules_are_sorted(self):
        priorities = [r.priority for r in DEFAULT_RULES]
        assert priorities == sorted(priorities)

    def test_default_rules_non_empty(self):
        assert len(DEFAULT_RULES) > 0

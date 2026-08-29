"""
quantlab_knowledge.recommendations
=====================================
Deterministic rule-based recommendation engine.

Rules are evaluated in priority order.  Each rule inspects the state of
a :class:`~quantlab_knowledge.knowledge.KnowledgeObject` and, when its
condition is satisfied, contributes a recommendation string.

No AI, no ML, no embeddings.  Pure deterministic logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from quantlab_knowledge.knowledge import KnowledgeObject

# ---------------------------------------------------------------------------
# Recommendation text constants
# ---------------------------------------------------------------------------

REC_REPEAT_LARGER_DATASET: str = "Repeat with larger dataset."
REC_RUN_BEARISH_REGIME: str = "Run in bearish regime."
REC_INCREASE_SAMPLE_SIZE: str = "Increase sample size."
REC_CONTRADICTORY_EVIDENCE: str = "Contradictory evidence exists."
REC_MORE_VALIDATION_REQUIRED: str = "More validation required."
REC_LOW_CONFIDENCE: str = "Confidence is low – gather more evidence."
REC_NO_EVIDENCE: str = "No evidence linked – attach evidence before drawing conclusions."
REC_NO_EXPERIMENTS: str = "No experiments linked – run at least one experiment."
REC_NO_VALIDATION: str = "No validation linked – validate experimental results."
REC_HIGH_CONFIDENCE_STABLE: str = "Knowledge is well-supported – consider publishing findings."

# ---------------------------------------------------------------------------
# Thresholds (deterministic, configurable at module level)
# ---------------------------------------------------------------------------

CONFIDENCE_LOW_THRESHOLD: float = 0.4
CONFIDENCE_HIGH_THRESHOLD: float = 0.85
MIN_EVIDENCE_COUNT: int = 3
MIN_VALIDATION_COUNT: int = 1
MIN_EXPERIMENT_COUNT: int = 1


# ---------------------------------------------------------------------------
# Rule interface
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RecommendationRule:
    """A single deterministic rule.

    Parameters
    ----------
    name:
        Unique rule name used in logging and diagnostics.
    recommendation:
        The recommendation string emitted when the rule fires.
    priority:
        Lower number = evaluated earlier.  Rules are sorted ascending.
    """

    name: str
    recommendation: str
    priority: int = 100

    def applies(self, knowledge: "KnowledgeObject") -> bool:  # pragma: no cover
        """Return True if this rule applies to *knowledge*."""
        raise NotImplementedError


# ---------------------------------------------------------------------------
# Concrete rules
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _NoEvidenceRule(RecommendationRule):
    name: str = "no_evidence"
    recommendation: str = REC_NO_EVIDENCE
    priority: int = 10

    def applies(self, knowledge: "KnowledgeObject") -> bool:
        return len(knowledge.evidence_ids) == 0


@dataclass(frozen=True)
class _NoExperimentsRule(RecommendationRule):
    name: str = "no_experiments"
    recommendation: str = REC_NO_EXPERIMENTS
    priority: int = 15

    def applies(self, knowledge: "KnowledgeObject") -> bool:
        return len(knowledge.experiment_ids) == 0


@dataclass(frozen=True)
class _NoValidationRule(RecommendationRule):
    name: str = "no_validation"
    recommendation: str = REC_NO_VALIDATION
    priority: int = 20

    def applies(self, knowledge: "KnowledgeObject") -> bool:
        return len(knowledge.validation_ids) < MIN_VALIDATION_COUNT


@dataclass(frozen=True)
class _ContradictoryEvidenceRule(RecommendationRule):
    name: str = "contradictory_evidence"
    recommendation: str = REC_CONTRADICTORY_EVIDENCE
    priority: int = 25

    def applies(self, knowledge: "KnowledgeObject") -> bool:
        return knowledge.has_contradictions


@dataclass(frozen=True)
class _LowConfidenceRule(RecommendationRule):
    name: str = "low_confidence"
    recommendation: str = REC_LOW_CONFIDENCE
    priority: int = 30

    def applies(self, knowledge: "KnowledgeObject") -> bool:
        return (
            len(knowledge.confidence_history) > 0
            and knowledge.current_confidence < CONFIDENCE_LOW_THRESHOLD
        )


@dataclass(frozen=True)
class _InsufficientEvidenceRule(RecommendationRule):
    name: str = "insufficient_evidence"
    recommendation: str = REC_INCREASE_SAMPLE_SIZE
    priority: int = 35

    def applies(self, knowledge: "KnowledgeObject") -> bool:
        return 0 < len(knowledge.evidence_ids) < MIN_EVIDENCE_COUNT


@dataclass(frozen=True)
class _RepeatLargerDatasetRule(RecommendationRule):
    name: str = "repeat_larger_dataset"
    recommendation: str = REC_REPEAT_LARGER_DATASET
    priority: int = 40

    def applies(self, knowledge: "KnowledgeObject") -> bool:
        # Fire when there is some evidence but no supporting evidence
        return len(knowledge.evidence_ids) > 0 and len(knowledge.supporting_evidence) == 0


@dataclass(frozen=True)
class _RunBearishRegimeRule(RecommendationRule):
    """Suggest bearish-regime testing when no regime tags are present."""

    name: str = "run_bearish_regime"
    recommendation: str = REC_RUN_BEARISH_REGIME
    priority: int = 50

    def applies(self, knowledge: "KnowledgeObject") -> bool:
        regime_tags = {"bearish", "bullish", "regime"}
        existing = {t.lower() for t in knowledge.tags}
        return bool(knowledge.experiment_ids) and not (regime_tags & existing)


@dataclass(frozen=True)
class _MoreValidationRule(RecommendationRule):
    name: str = "more_validation"
    recommendation: str = REC_MORE_VALIDATION_REQUIRED
    priority: int = 55

    def applies(self, knowledge: "KnowledgeObject") -> bool:
        return (
            len(knowledge.evidence_ids) >= MIN_EVIDENCE_COUNT
            and len(knowledge.validation_ids) < 2
        )


@dataclass(frozen=True)
class _HighConfidenceStableRule(RecommendationRule):
    name: str = "high_confidence_stable"
    recommendation: str = REC_HIGH_CONFIDENCE_STABLE
    priority: int = 90

    def applies(self, knowledge: "KnowledgeObject") -> bool:
        return (
            knowledge.current_confidence >= CONFIDENCE_HIGH_THRESHOLD
            and len(knowledge.contradicting_evidence) == 0
            and len(knowledge.validation_ids) >= MIN_VALIDATION_COUNT
        )


# ---------------------------------------------------------------------------
# Default rule set (sorted ascending by priority)
# ---------------------------------------------------------------------------

DEFAULT_RULES: list[RecommendationRule] = sorted(
    [
        _NoEvidenceRule(),
        _NoExperimentsRule(),
        _NoValidationRule(),
        _ContradictoryEvidenceRule(),
        _LowConfidenceRule(),
        _InsufficientEvidenceRule(),
        _RepeatLargerDatasetRule(),
        _RunBearishRegimeRule(),
        _MoreValidationRule(),
        _HighConfidenceStableRule(),
    ],
    key=lambda r: r.priority,
)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def generate_recommendations(
    knowledge: "KnowledgeObject",
    *,
    rules: list[RecommendationRule] | None = None,
) -> tuple[str, ...]:
    """Return a deterministic tuple of recommendations for *knowledge*.

    Parameters
    ----------
    knowledge:
        The :class:`~quantlab_knowledge.knowledge.KnowledgeObject` to evaluate.
    rules:
        Override the rule set.  Defaults to :data:`DEFAULT_RULES`.

    Returns
    -------
    tuple[str, ...]
        Zero or more recommendation strings in priority order.
        Duplicates are suppressed.
    """
    rule_set = sorted(rules or DEFAULT_RULES, key=lambda r: r.priority)
    seen: set[str] = set()
    result: list[str] = []
    for rule in rule_set:
        rec = rule.recommendation
        if rule.applies(knowledge) and rec not in seen:
            seen.add(rec)
            result.append(rec)
    return tuple(result)

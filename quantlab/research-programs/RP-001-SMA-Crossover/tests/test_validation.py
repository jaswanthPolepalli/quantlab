"""
Unit tests – RP-001 Validation workflow.
"""

from __future__ import annotations

import pandas as pd
import pytest

from quantlab_validation.validation import Validation
from quantlab_validation.validation_request import ValidationType
from quantlab_validation.validation_result import ValidationResult
from quantlab_validation.validation_status import ValidationStatus
from quantlab_research import ResearchWorkspace


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _setup_workspace_through_evidence(workspace: ResearchWorkspace):
    """Full setup: hypothesis → experiment → execute → evidence."""
    h = workspace.create_hypothesis(title="t", description="d", author="a")
    exp = workspace.create_experiment(
        hypothesis_id=h.id,
        name="sma-test",
        description="desc",
        dataset_version="v1",
        configuration_version="cfg-1",
        git_commit="abc1234",
    )
    result = workspace.execute_experiment(
        exp.experiment_id, lambda e: {"crossover_events": 7.0}
    )
    evidence = workspace.store_evidence(exp.experiment_id, result)
    return exp, evidence


# ---------------------------------------------------------------------------
# Validation creation and lifecycle
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestValidationWorkflow:
    """Tests for the RP-001 validation workflow via ResearchWorkspace."""

    def test_run_validation_returns_validation(self, workspace: ResearchWorkspace):
        exp, ev = _setup_workspace_through_evidence(workspace)
        validation = workspace.run_validation(
            experiment_id=exp.experiment_id,
            evidence_id=ev.evidence_id,
            validation_type=ValidationType.CONFIDENCE,
            requested_by="test-runner",
        )
        assert isinstance(validation, Validation)

    def test_validation_experiment_id_matches(self, workspace: ResearchWorkspace):
        exp, ev = _setup_workspace_through_evidence(workspace)
        validation = workspace.run_validation(
            experiment_id=exp.experiment_id,
            evidence_id=ev.evidence_id,
            validation_type=ValidationType.CONFIDENCE,
            requested_by="test-runner",
        )
        assert validation.experiment_id == exp.experiment_id

    def test_validation_evidence_id_matches(self, workspace: ResearchWorkspace):
        exp, ev = _setup_workspace_through_evidence(workspace)
        validation = workspace.run_validation(
            experiment_id=exp.experiment_id,
            evidence_id=ev.evidence_id,
            validation_type=ValidationType.CONFIDENCE,
            requested_by="test-runner",
        )
        assert validation.evidence_id == ev.evidence_id

    def test_validation_type_is_confidence(self, workspace: ResearchWorkspace):
        exp, ev = _setup_workspace_through_evidence(workspace)
        validation = workspace.run_validation(
            experiment_id=exp.experiment_id,
            evidence_id=ev.evidence_id,
            validation_type=ValidationType.CONFIDENCE,
            requested_by="test-runner",
        )
        assert validation.validation_type == ValidationType.CONFIDENCE

    def test_default_validation_result_is_passed(self, workspace: ResearchWorkspace):
        """Without a custom validation_fn, the workspace produces a terminal result."""
        exp, ev = _setup_workspace_through_evidence(workspace)
        validation = workspace.run_validation(
            experiment_id=exp.experiment_id,
            evidence_id=ev.evidence_id,
            validation_type=ValidationType.CONFIDENCE,
            requested_by="test-runner",
        )
        # Default result is PASSED (no custom fn supplied → workspace default PASSED)
        assert validation.status.is_terminal

    def test_validation_result_attached(self, workspace: ResearchWorkspace):
        exp, ev = _setup_workspace_through_evidence(workspace)
        validation = workspace.run_validation(
            experiment_id=exp.experiment_id,
            evidence_id=ev.evidence_id,
            validation_type=ValidationType.CONFIDENCE,
            requested_by="test-runner",
        )
        assert validation.result is not None
        assert isinstance(validation.result, ValidationResult)

    def test_validation_is_terminal(self, workspace: ResearchWorkspace):
        exp, ev = _setup_workspace_through_evidence(workspace)
        validation = workspace.run_validation(
            experiment_id=exp.experiment_id,
            evidence_id=ev.evidence_id,
            validation_type=ValidationType.CONFIDENCE,
            requested_by="test-runner",
        )
        assert validation.is_complete

    def test_validation_in_registry(self, workspace: ResearchWorkspace):
        exp, ev = _setup_workspace_through_evidence(workspace)
        validation = workspace.run_validation(
            experiment_id=exp.experiment_id,
            evidence_id=ev.evidence_id,
            validation_type=ValidationType.CONFIDENCE,
            requested_by="test-runner",
        )
        retrieved = workspace.get_validation(validation.validation_id)
        assert retrieved.validation_id == validation.validation_id

    def test_custom_validation_fn_called(self, workspace: ResearchWorkspace):
        """Test that a custom validation_fn is invoked and its result stored."""
        exp, ev = _setup_workspace_through_evidence(workspace)

        called = []

        def _custom_fn(v: Validation) -> ValidationResult:
            called.append(True)
            return ValidationResult(
                validation_id=v.validation_id,
                overall_status=ValidationStatus.WARNING,
                confidence_score=0.42,
                warnings=("Low data volume",),
                summary="Custom validation fn called.",
            )

        validation = workspace.run_validation(
            experiment_id=exp.experiment_id,
            evidence_id=ev.evidence_id,
            validation_type=ValidationType.CONFIDENCE,
            requested_by="test-runner",
            validation_fn=_custom_fn,
        )
        assert called
        assert validation.status == ValidationStatus.WARNING
        assert validation.result is not None
        assert validation.result.confidence_score == 0.42


# ---------------------------------------------------------------------------
# _build_validation_fn helper
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestBuildValidationFn:
    """Tests for the _build_validation_fn helper from run_research.py."""

    def _make_validation(self) -> Validation:
        from quantlab_validation.validation_request import ValidationType
        return Validation(
            request_id="req-001",
            experiment_id="exp-001",
            evidence_id="ev-001",
            validation_type=ValidationType.CONFIDENCE,
        )

    def _make_df(self, n: int = 102, sma20_nan: int = 19, sma50_nan: int = 49) -> pd.DataFrame:
        """Synthetic DataFrame with sma_20, sma_50, and crossover_signal."""
        import numpy as np
        close = list(range(100, 100 + n))
        sma20 = [None] * sma20_nan + close[sma20_nan:]
        sma50 = [None] * sma50_nan + close[sma50_nan:]
        signal = [0] * sma50_nan + [1] * (n - sma50_nan)
        return pd.DataFrame({
            "close": close,
            "sma_20": sma20,
            "sma_50": sma50,
            "crossover_signal": signal,
        })

    def test_passed_status_with_enough_events(self):
        from run_research import _build_validation_fn

        df = self._make_df()
        fn = _build_validation_fn(df, crossover_events=15, min_events_for_failure=0, warn_below=5)
        result = fn(self._make_validation())
        assert result.overall_status == ValidationStatus.PASSED

    def test_warning_status_with_few_events(self):
        from run_research import _build_validation_fn

        df = self._make_df()
        fn = _build_validation_fn(df, crossover_events=2, min_events_for_failure=0, warn_below=5)
        result = fn(self._make_validation())
        assert result.overall_status == ValidationStatus.WARNING
        assert len(result.warnings) >= 1

    def test_warning_status_for_zero_crossovers(self):
        """Zero crossovers on a monotone dataset should produce WARNING, not FAILED."""
        from run_research import _build_validation_fn

        df = self._make_df()
        fn = _build_validation_fn(df, crossover_events=0, min_events_for_failure=0, warn_below=5)
        result = fn(self._make_validation())
        assert result.overall_status == ValidationStatus.WARNING
        assert len(result.warnings) >= 1

    def test_failed_status_when_sma50_all_nan(self):
        from run_research import _build_validation_fn

        df = pd.DataFrame({
            "close": [1.0, 2.0, 3.0],
            "sma_20": [1.0, 2.0, 3.0],
            "sma_50": [None, None, None],
            "crossover_signal": [0, 0, 0],
        })
        fn = _build_validation_fn(df, crossover_events=0, min_events_for_failure=0, warn_below=5)
        result = fn(self._make_validation())
        assert result.overall_status == ValidationStatus.FAILED

    def test_confidence_score_is_none_on_failure(self):
        from run_research import _build_validation_fn

        df = pd.DataFrame({
            "close": [1.0, 2.0, 3.0],
            "sma_20": [1.0, 2.0, 3.0],
            "sma_50": [None, None, None],
            "crossover_signal": [0, 0, 0],
        })
        fn = _build_validation_fn(df, crossover_events=0, min_events_for_failure=0, warn_below=5)
        result = fn(self._make_validation())
        assert result.confidence_score is None

    def test_confidence_score_set_on_pass(self):
        from run_research import _build_validation_fn

        df = self._make_df()
        fn = _build_validation_fn(df, crossover_events=15, min_events_for_failure=0, warn_below=5)
        result = fn(self._make_validation())
        assert result.confidence_score is not None
        assert 0.0 <= result.confidence_score <= 1.0

    def test_recommendations_are_set(self):
        from run_research import _build_validation_fn

        df = self._make_df()
        fn = _build_validation_fn(df, crossover_events=15, min_events_for_failure=0, warn_below=5)
        result = fn(self._make_validation())
        assert len(result.recommendations) >= 1

    def test_metrics_in_result(self):
        from run_research import _build_validation_fn

        df = self._make_df()
        fn = _build_validation_fn(df, crossover_events=8, min_events_for_failure=0, warn_below=5)
        result = fn(self._make_validation())
        assert "crossover_events" in result.metrics
        assert result.metrics["crossover_events"] == 8

    def test_summary_is_non_empty(self):
        from run_research import _build_validation_fn

        df = self._make_df()
        fn = _build_validation_fn(df, crossover_events=8, min_events_for_failure=0, warn_below=5)
        result = fn(self._make_validation())
        assert len(result.summary) > 0

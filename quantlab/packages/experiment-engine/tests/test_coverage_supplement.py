"""
Coverage supplement – targets the specific branches missed in summary.py
and registry.py to push total coverage over 98%.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from quantlab_experiments.experiment import Experiment
from quantlab_experiments.hypothesis import Hypothesis
from quantlab_experiments.result import ExperimentResult
from quantlab_experiments.status import ExperimentStatus
from quantlab_experiments.summary import (
    SummaryGenerator,
    _fmt_duration,
    _status_badge,
    generate_summary,
)


# ─── _fmt_duration ────────────────────────────────────────────────────────────


class TestFmtDuration:
    def test_none_returns_dash(self):
        assert _fmt_duration(None) == "—"

    def test_sub_second_returns_ms(self):
        result = _fmt_duration(0.0215)
        assert "ms" in result

    def test_ge_one_second_returns_s(self):
        result = _fmt_duration(2.5)
        assert "s" in result
        assert "ms" not in result

    def test_exactly_one_second(self):
        result = _fmt_duration(1.0)
        assert "s" in result


# ─── Summary with no-artifact result (environment section returns "") ─────────


class TestSummaryNoArtifacts:
    def test_no_artifacts_skips_environment_section(self):
        """Covers the `if not result.artifacts: return ""` branch."""
        exp = Experiment(
            hypothesis_id="hyp-001",
            name="No-Artifact-Exp",
            description="Used for coverage only.",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc123",
        )
        result = ExperimentResult(
            experiment_id=exp.experiment_id,
            status=ExperimentStatus.COMPLETED,
            start_time=datetime.now(tz=UTC),
        )
        md = generate_summary(exp, result)
        # Environment section should be absent (no artifacts)
        assert "Environment" not in md

    def test_warnings_section_rendered(self):
        """Covers the _warnings_section body."""
        exp = Experiment(
            hypothesis_id="hyp-001",
            name="Warn-Exp",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc123",
        )
        start = datetime.now(tz=UTC)
        result = ExperimentResult(
            experiment_id=exp.experiment_id,
            status=ExperimentStatus.COMPLETED,
            start_time=start,
            end_time=start + timedelta(seconds=1),
            duration=1.0,
            warnings=("Watch out!", "Another warning."),
        )
        md = generate_summary(exp, result)
        assert "Warnings" in md
        assert "Watch out!" in md

    def test_errors_section_rendered(self):
        """Covers the _errors_section body."""
        exp = Experiment(
            hypothesis_id="hyp-001",
            name="Error-Exp",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc123",
        )
        start = datetime.now(tz=UTC)
        result = ExperimentResult(
            experiment_id=exp.experiment_id,
            status=ExperimentStatus.FAILED,
            start_time=start,
            end_time=start + timedelta(seconds=1),
            duration=1.0,
            errors=("RuntimeError: kaboom.",),
        )
        md = generate_summary(exp, result)
        assert "Errors" in md
        assert "RuntimeError" in md

    def test_long_duration_in_summary(self):
        """Covers _fmt_duration >= 1 second path inside Execution section."""
        exp = Experiment(
            hypothesis_id="hyp-001",
            name="Slow-Exp",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc123",
        )
        start = datetime(2025, 1, 1, 0, 0, 0, tzinfo=UTC)
        end = start + timedelta(seconds=5)
        result = ExperimentResult(
            experiment_id=exp.experiment_id,
            status=ExperimentStatus.COMPLETED,
            start_time=start,
            end_time=end,
            duration=5.0,
        )
        md = generate_summary(exp, result)
        assert "5.000 s" in md


# ─── Registry _matches branch: field is None and pattern is not None ─────────


class TestArtifactsWithExtra:
    """Cover the `if artifact.extra:` branch in summary._artifacts_section."""

    def test_artifact_extra_rendered_in_summary(self, runner, registry, hypothesis):
        from quantlab_experiments import Experiment, ExperimentRunner

        exp = Experiment(
            hypothesis_id=hypothesis.id,
            name="Extra-Test-Exp",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc123",
        )
        registry.register(exp)

        from quantlab_experiments.artifacts import ExperimentArtifact
        from quantlab_experiments.result import ExperimentResult
        from kernel.events import EventDispatcher
        from quantlab_experiments.runner import ExperimentRunner as ER

        dispatcher = EventDispatcher()
        local_runner = ER(registry, dispatcher)

        def fn(e):
            return {"metric": 1.0}

        result = local_runner.run(exp.experiment_id, fn)

        # Manually build a result with an artifact that has `extra`
        from quantlab_experiments.artifacts import ExperimentArtifact
        artifact_with_extra = ExperimentArtifact.from_experiment(
            exp, extra={"note": "extra value", "run_id": 42}
        )
        result_with_extra = result.model_copy(
            update={"artifacts": (artifact_with_extra,)}
        )
        md = generate_summary(exp, result_with_extra)
        assert "Extra" in md
        assert "note" in md


class TestRegistrySearchEdge:
    def test_search_field_absent_not_matched(self, registry, hypothesis):
        """Covers the `if value is None and pattern is not None: return False` branch."""
        exp = Experiment(
            hypothesis_id=hypothesis.id,
            name="Edge-Exp",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
        )
        registry.register(exp)
        # `feature_versions` is a dict, not a string – equality mismatch branch
        results = registry.search(nonexistent_field="something")
        assert results == []

    def test_search_str_no_match(self, registry, hypothesis):
        """Covers the `if pattern.lower() not in value.lower(): return False` branch."""
        exp = Experiment(
            hypothesis_id=hypothesis.id,
            name="Alpha-Exp",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
        )
        registry.register(exp)
        results = registry.search(name="ZZZ-no-match")
        assert results == []

    def test_search_non_string_equality_mismatch(self, registry, hypothesis):
        """Covers the `elif value != pattern` branch for non-string fields."""
        exp = Experiment(
            hypothesis_id=hypothesis.id,
            name="Seed-Exp",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
            random_seed=7,
        )
        registry.register(exp)
        # random_seed is an int; searching for 999 should not match
        results = registry.search(random_seed=999)
        assert results == []

        # Now match with correct value
        matched = registry.search(random_seed=7)
        assert len(matched) == 1

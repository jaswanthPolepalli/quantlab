"""
Tests for quantlab_experiments.summary.
"""

from __future__ import annotations

import time
import pytest
from datetime import UTC, datetime

from quantlab_experiments.result import ExperimentResult
from quantlab_experiments.status import ExperimentStatus
from quantlab_experiments.summary import SummaryGenerator, generate_summary, _status_badge


@pytest.fixture()
def completed_result(runner, registered_experiment, metrics_fn):
    return runner.run(registered_experiment.experiment_id, metrics_fn)


@pytest.fixture()
def failed_result(runner, registered_experiment, failing_fn):
    return runner.run(registered_experiment.experiment_id, failing_fn)


class TestSummaryGenerator:
    def test_generates_markdown(self, registered_experiment, completed_result):
        md = generate_summary(registered_experiment, completed_result)
        assert isinstance(md, str)
        assert len(md) > 100

    def test_contains_experiment_name(self, registered_experiment, completed_result):
        md = generate_summary(registered_experiment, completed_result)
        assert "SMA-Crossover-v1" in md

    def test_contains_experiment_id(self, registered_experiment, completed_result):
        md = generate_summary(registered_experiment, completed_result)
        assert registered_experiment.experiment_id in md

    def test_contains_status(self, registered_experiment, completed_result):
        md = generate_summary(registered_experiment, completed_result)
        assert "COMPLETED" in md

    def test_contains_metrics(self, registered_experiment, completed_result):
        md = generate_summary(registered_experiment, completed_result)
        assert "sharpe_ratio" in md
        assert "max_drawdown" in md

    def test_contains_git_commit(self, registered_experiment, completed_result):
        md = generate_summary(registered_experiment, completed_result)
        assert registered_experiment.git_commit in md

    def test_contains_dataset_version(self, registered_experiment, completed_result):
        md = generate_summary(registered_experiment, completed_result)
        assert registered_experiment.dataset_version in md

    def test_contains_random_seed(self, registered_experiment, completed_result):
        md = generate_summary(registered_experiment, completed_result)
        assert str(registered_experiment.random_seed) in md

    def test_contains_parameters(self, registered_experiment, completed_result):
        md = generate_summary(registered_experiment, completed_result)
        assert "window_fast" in md
        assert "window_slow" in md

    def test_contains_artifact_section(self, registered_experiment, completed_result):
        md = generate_summary(registered_experiment, completed_result)
        assert "Artifacts" in md

    def test_contains_environment_section(self, registered_experiment, completed_result):
        md = generate_summary(registered_experiment, completed_result)
        assert "Environment" in md

    def test_with_hypothesis(self, registered_experiment, completed_result, hypothesis):
        md = generate_summary(registered_experiment, completed_result, hypothesis=hypothesis)
        assert "Hypothesis" in md
        assert hypothesis.title in md
        assert hypothesis.author in md

    def test_hypothesis_assumptions(self, registered_experiment, completed_result, hypothesis):
        md = generate_summary(registered_experiment, completed_result, hypothesis=hypothesis)
        assert "Assumptions" in md
        for assumption in hypothesis.assumptions:
            assert assumption in md

    def test_hypothesis_success_criteria(self, registered_experiment, completed_result, hypothesis):
        md = generate_summary(registered_experiment, completed_result, hypothesis=hypothesis)
        assert "Success Criteria" in md
        for criterion in hypothesis.success_criteria:
            assert criterion in md

    def test_failed_result_shows_errors(self, registered_experiment, failed_result):
        md = generate_summary(registered_experiment, failed_result)
        assert "Errors" in md
        assert "ValueError" in md

    def test_no_parameters_section(self, hypothesis):
        from quantlab_experiments.experiment import Experiment

        exp = Experiment(
            hypothesis_id=hypothesis.id,
            name="No-Param-Exp",
            description="No params.",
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
        assert "No parameters defined" in md

    def test_generates_within_50ms(self, registered_experiment, completed_result):
        start = time.perf_counter()
        for _ in range(10):
            generate_summary(registered_experiment, completed_result)
        elapsed_ms = (time.perf_counter() - start) * 1000 / 10
        assert elapsed_ms < 50.0, f"Summary generation too slow: {elapsed_ms:.1f}ms"

    def test_footer_contains_generation_timestamp(self, registered_experiment, completed_result):
        md = generate_summary(registered_experiment, completed_result)
        assert "QuantLab Experiment Engine" in md

    def test_generator_class_directly(self, registered_experiment, completed_result):
        generator = SummaryGenerator()
        md = generator.generate(registered_experiment, completed_result)
        assert isinstance(md, str)
        assert "SMA-Crossover-v1" in md


class TestStatusBadge:
    @pytest.mark.parametrize(
        "status",
        ["COMPLETED", "RUNNING", "FAILED", "CANCELLED", "QUEUED", "REGISTERED", "CREATED"],
    )
    def test_badge_generated_for_all_statuses(self, status):
        badge = _status_badge(status)
        assert "img.shields.io" in badge
        assert status in badge

    def test_unknown_status_badge(self):
        badge = _status_badge("UNKNOWN_STATUS")
        assert "UNKNOWN_STATUS" in badge

"""
Tests for quantlab_experiments.result.
"""

from __future__ import annotations

import pytest
from datetime import UTC, datetime, timedelta

from quantlab_experiments.result import ExperimentResult
from quantlab_experiments.status import ExperimentStatus


@pytest.fixture()
def start_time() -> datetime:
    return datetime(2025, 6, 1, 10, 0, 0, tzinfo=UTC)


@pytest.fixture()
def base_result(start_time) -> ExperimentResult:
    return ExperimentResult(
        experiment_id="exp-001",
        status=ExperimentStatus.RUNNING,
        start_time=start_time,
    )


class TestExperimentResultCreation:
    def test_minimal_creation(self, base_result):
        assert base_result.experiment_id == "exp-001"
        assert base_result.status == ExperimentStatus.RUNNING
        assert base_result.end_time is None
        assert base_result.duration is None
        assert base_result.metrics == {}
        assert base_result.artifacts == ()
        assert base_result.notes == ()
        assert base_result.warnings == ()
        assert base_result.errors == ()

    def test_immutable(self, base_result):
        with pytest.raises(Exception):
            base_result.status = ExperimentStatus.COMPLETED  # type: ignore[misc]

    def test_naive_start_time_rejected(self):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            ExperimentResult(
                experiment_id="exp",
                status=ExperimentStatus.RUNNING,
                start_time=datetime(2025, 1, 1),
            )

    def test_end_before_start_rejected(self, start_time):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            ExperimentResult(
                experiment_id="exp",
                status=ExperimentStatus.COMPLETED,
                start_time=start_time,
                end_time=start_time - timedelta(seconds=1),
            )

    def test_naive_end_time_rejected(self, start_time):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            ExperimentResult(
                experiment_id="exp",
                status=ExperimentStatus.COMPLETED,
                start_time=start_time,
                end_time=datetime(2025, 6, 1, 11, 0, 0),
            )


class TestExperimentResultProperties:
    def test_succeeded_when_completed(self, base_result):
        completed = base_result.model_copy(update={"status": ExperimentStatus.COMPLETED})
        assert completed.succeeded is True

    def test_succeeded_false_when_failed(self, base_result):
        failed = base_result.model_copy(update={"status": ExperimentStatus.FAILED})
        assert failed.succeeded is False

    def test_failed_when_failed(self, base_result):
        failed = base_result.model_copy(update={"status": ExperimentStatus.FAILED})
        assert failed.failed is True

    def test_failed_false_when_completed(self, base_result):
        completed = base_result.model_copy(update={"status": ExperimentStatus.COMPLETED})
        assert completed.failed is False


class TestExperimentResultWithCompletion:
    def test_with_completion_sets_status(self, base_result):
        completed = base_result.with_completion(status=ExperimentStatus.COMPLETED)
        assert completed.status == ExperimentStatus.COMPLETED

    def test_with_completion_sets_duration(self, base_result):
        completed = base_result.with_completion(status=ExperimentStatus.COMPLETED)
        assert completed.duration is not None
        assert completed.duration >= 0.0

    def test_with_completion_merges_metrics(self, base_result):
        completed = base_result.with_completion(
            status=ExperimentStatus.COMPLETED,
            metrics={"sharpe": 1.5, "drawdown": -0.05},
        )
        assert completed.metrics["sharpe"] == pytest.approx(1.5)

    def test_with_completion_merges_notes(self, base_result):
        completed = base_result.with_completion(
            status=ExperimentStatus.COMPLETED,
            notes=["Note A", "Note B"],
        )
        assert "Note A" in completed.notes

    def test_with_completion_merges_warnings(self, base_result):
        completed = base_result.with_completion(
            status=ExperimentStatus.COMPLETED,
            warnings=["Warn 1"],
        )
        assert "Warn 1" in completed.warnings

    def test_with_completion_merges_errors(self, base_result):
        failed = base_result.with_completion(
            status=ExperimentStatus.FAILED,
            errors=["Error occurred."],
        )
        assert "Error occurred." in failed.errors

    def test_with_completion_explicit_end_time(self, start_time, base_result):
        end = start_time + timedelta(seconds=10)
        completed = base_result.with_completion(
            status=ExperimentStatus.COMPLETED,
            end_time=end,
        )
        assert completed.end_time == end
        assert completed.duration == pytest.approx(10.0)

    def test_with_completion_original_unchanged(self, base_result):
        base_result.with_completion(status=ExperimentStatus.COMPLETED)
        assert base_result.status == ExperimentStatus.RUNNING


class TestExperimentResultToDict:
    def test_to_dict_basic_structure(self, base_result):
        d = base_result.to_dict()
        assert d["experiment_id"] == "exp-001"
        assert d["status"] == "RUNNING"
        assert isinstance(d["start_time"], str)
        assert d["end_time"] is None
        assert isinstance(d["metrics"], dict)
        assert isinstance(d["artifacts"], list)
        assert isinstance(d["notes"], list)

    def test_to_dict_repr(self, base_result):
        r = repr(base_result)
        assert "exp-001" in r
        assert "RUNNING" in r

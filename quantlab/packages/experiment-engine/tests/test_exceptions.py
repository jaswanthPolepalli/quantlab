"""
Tests for quantlab_experiments.exceptions.
"""

from __future__ import annotations

import pytest

from quantlab_experiments.exceptions import (
    ArtifactException,
    ExperimentAlreadyExistsException,
    ExperimentAlreadyRunningException,
    ExperimentCancelledException,
    ExperimentEngineException,
    ExperimentNotFoundException,
    InvalidExperimentException,
    InvalidStatusTransitionException,
    RunnerException,
)


class TestExperimentEngineException:
    def test_base_message(self):
        exc = ExperimentEngineException("Something failed.")
        assert str(exc) == "Something failed."
        assert exc.experiment_id is None

    def test_with_experiment_id(self):
        exc = ExperimentEngineException("Failed.", experiment_id="eid-1")
        assert "eid-1" in str(exc)
        assert exc.experiment_id == "eid-1"

    def test_is_exception(self):
        exc = ExperimentEngineException("x")
        assert isinstance(exc, Exception)


class TestExperimentAlreadyExistsException:
    def test_message(self):
        exc = ExperimentAlreadyExistsException("eid-123")
        assert "eid-123" in str(exc)
        assert exc.experiment_id == "eid-123"

    def test_is_engine_exception(self):
        exc = ExperimentAlreadyExistsException("x")
        assert isinstance(exc, ExperimentEngineException)


class TestExperimentNotFoundException:
    def test_message(self):
        exc = ExperimentNotFoundException("missing-id")
        assert "missing-id" in str(exc)
        assert exc.experiment_id == "missing-id"

    def test_is_engine_exception(self):
        exc = ExperimentNotFoundException("x")
        assert isinstance(exc, ExperimentEngineException)


class TestInvalidExperimentException:
    def test_message_without_id(self):
        exc = InvalidExperimentException("Bad experiment.")
        assert "Bad experiment." in str(exc)

    def test_message_with_id(self):
        exc = InvalidExperimentException("Bad.", experiment_id="eid")
        assert "eid" in str(exc)

    def test_is_engine_exception(self):
        exc = InvalidExperimentException("x")
        assert isinstance(exc, ExperimentEngineException)


class TestInvalidStatusTransitionException:
    def test_attributes(self):
        exc = InvalidStatusTransitionException("CREATED", "COMPLETED", "eid-99")
        assert exc.from_status == "CREATED"
        assert exc.to_status == "COMPLETED"
        assert exc.experiment_id == "eid-99"
        assert "CREATED" in str(exc)
        assert "COMPLETED" in str(exc)

    def test_is_engine_exception(self):
        exc = InvalidStatusTransitionException("A", "B", "eid")
        assert isinstance(exc, ExperimentEngineException)


class TestRunnerException:
    def test_is_engine_exception(self):
        exc = RunnerException("Runner failed.", experiment_id="eid")
        assert isinstance(exc, ExperimentEngineException)


class TestExperimentAlreadyRunningException:
    def test_message(self):
        exc = ExperimentAlreadyRunningException("running-id")
        assert "running-id" in str(exc)
        assert exc.experiment_id == "running-id"

    def test_is_runner_exception(self):
        exc = ExperimentAlreadyRunningException("x")
        assert isinstance(exc, RunnerException)


class TestExperimentCancelledException:
    def test_message(self):
        exc = ExperimentCancelledException("cancelled-id")
        assert "cancelled-id" in str(exc)
        assert exc.experiment_id == "cancelled-id"

    def test_is_runner_exception(self):
        exc = ExperimentCancelledException("x")
        assert isinstance(exc, RunnerException)


class TestArtifactException:
    def test_is_engine_exception(self):
        exc = ArtifactException("Artifact error.")
        assert isinstance(exc, ExperimentEngineException)

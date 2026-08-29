"""
Tests for quantlab_experiments.artifacts.
"""

from __future__ import annotations

import pytest
from datetime import UTC, datetime

from quantlab_experiments.artifacts import ExperimentArtifact
from quantlab_experiments.metadata import EnvironmentMetadata


class TestExperimentArtifact:
    def test_from_experiment_captures_fields(self, experiment):
        artifact = ExperimentArtifact.from_experiment(experiment)
        assert artifact.experiment_id == experiment.experiment_id
        assert artifact.hypothesis_id == experiment.hypothesis_id
        assert artifact.configuration_version == experiment.configuration_version
        assert artifact.dataset_version == experiment.dataset_version
        assert artifact.git_commit == experiment.git_commit
        assert artifact.random_seed == experiment.random_seed
        assert artifact.parameters == dict(experiment.parameters)

    def test_from_experiment_captures_environment(self, experiment):
        artifact = ExperimentArtifact.from_experiment(experiment)
        assert isinstance(artifact.environment, EnvironmentMetadata)
        assert artifact.environment.python_version != ""

    def test_from_experiment_default_timestamp(self, experiment):
        before = datetime.now(tz=UTC)
        artifact = ExperimentArtifact.from_experiment(experiment)
        after = datetime.now(tz=UTC)
        assert before <= artifact.execution_timestamp <= after

    def test_from_experiment_custom_timestamp(self, experiment):
        ts = datetime(2025, 1, 15, 12, 0, 0, tzinfo=UTC)
        artifact = ExperimentArtifact.from_experiment(experiment, execution_timestamp=ts)
        assert artifact.execution_timestamp == ts

    def test_from_experiment_duration_none(self, experiment):
        artifact = ExperimentArtifact.from_experiment(experiment)
        assert artifact.execution_duration_seconds is None

    def test_from_experiment_with_duration(self, experiment):
        artifact = ExperimentArtifact.from_experiment(experiment, execution_duration_seconds=3.14)
        assert artifact.execution_duration_seconds == pytest.approx(3.14)

    def test_with_duration_returns_new(self, experiment):
        artifact = ExperimentArtifact.from_experiment(experiment)
        updated = artifact.with_duration(5.0)
        assert updated.execution_duration_seconds == pytest.approx(5.0)
        assert artifact.execution_duration_seconds is None  # original unchanged

    def test_from_experiment_with_extra(self, experiment):
        artifact = ExperimentArtifact.from_experiment(experiment, extra={"run_id": "r1"})
        assert artifact.extra["run_id"] == "r1"

    def test_from_experiment_feature_versions(self, experiment):
        artifact = ExperimentArtifact.from_experiment(experiment)
        assert artifact.feature_versions == dict(experiment.feature_versions)

    def test_immutable(self, experiment):
        artifact = ExperimentArtifact.from_experiment(experiment)
        with pytest.raises(Exception):
            artifact.git_commit = "changed"  # type: ignore[misc]

    def test_to_dict(self, experiment):
        artifact = ExperimentArtifact.from_experiment(experiment, execution_duration_seconds=1.0)
        d = artifact.to_dict()
        assert d["experiment_id"] == experiment.experiment_id
        assert isinstance(d["execution_timestamp"], str)
        assert isinstance(d["environment"], dict)
        assert d["execution_duration_seconds"] == pytest.approx(1.0)

    def test_repr(self, experiment):
        artifact = ExperimentArtifact.from_experiment(experiment)
        r = repr(artifact)
        assert experiment.git_commit in r


class TestEnvironmentMetadata:
    def test_capture(self):
        env = EnvironmentMetadata.capture()
        assert env.python_version != ""
        assert env.platform_system != ""
        assert env.captured_at.tzinfo is not None

    def test_to_dict(self):
        env = EnvironmentMetadata.capture()
        d = env.to_dict()
        assert isinstance(d["captured_at"], str)
        assert "python_version" in d
        assert "platform_system" in d

    def test_immutable(self):
        env = EnvironmentMetadata.capture()
        with pytest.raises(Exception):
            env.python_version = "changed"  # type: ignore[misc]

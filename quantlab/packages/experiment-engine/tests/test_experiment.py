"""
Tests for quantlab_experiments.experiment.
"""

from __future__ import annotations

import pytest
from datetime import UTC, datetime

from quantlab_experiments.experiment import Experiment
from quantlab_experiments.status import ExperimentStatus


class TestExperimentCreation:
    def test_minimal_creation(self, experiment):
        assert experiment.name == "SMA-Crossover-v1"
        assert experiment.status == ExperimentStatus.CREATED
        assert isinstance(experiment.experiment_id, str)
        assert len(experiment.experiment_id) == 36

    def test_unique_ids(self, hypothesis):
        e1 = Experiment(
            hypothesis_id=hypothesis.id,
            name="E1",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
        )
        e2 = Experiment(
            hypothesis_id=hypothesis.id,
            name="E2",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
        )
        assert e1.experiment_id != e2.experiment_id

    def test_default_random_seed(self, hypothesis):
        e = Experiment(
            hypothesis_id=hypothesis.id,
            name="E",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
        )
        assert e.random_seed == 42

    def test_custom_seed(self, hypothesis):
        e = Experiment(
            hypothesis_id=hypothesis.id,
            name="E",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
            random_seed=99,
        )
        assert e.random_seed == 99

    def test_negative_seed_rejected(self, hypothesis):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            Experiment(
                hypothesis_id=hypothesis.id,
                name="E",
                description="d",
                dataset_version="v1",
                configuration_version="c1",
                git_commit="abc",
                random_seed=-1,
            )

    def test_created_at_utc(self, experiment):
        assert experiment.created_at.tzinfo is not None

    def test_naive_timestamp_rejected(self, hypothesis):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            Experiment(
                hypothesis_id=hypothesis.id,
                name="E",
                description="d",
                dataset_version="v1",
                configuration_version="c1",
                git_commit="abc",
                created_at=datetime(2025, 1, 1),
            )

    def test_immutable(self, experiment):
        with pytest.raises(Exception):
            experiment.name = "Changed"  # type: ignore[misc]

    def test_with_status_returns_new_instance(self, experiment):
        updated = experiment.with_status(ExperimentStatus.REGISTERED)
        assert updated.status == ExperimentStatus.REGISTERED
        assert experiment.status == ExperimentStatus.CREATED  # original unchanged
        assert updated.experiment_id == experiment.experiment_id

    def test_to_dict(self, experiment):
        d = experiment.to_dict()
        assert d["name"] == "SMA-Crossover-v1"
        assert d["status"] == "CREATED"
        assert isinstance(d["created_at"], str)
        assert isinstance(d["feature_versions"], dict)
        assert isinstance(d["parameters"], dict)

    def test_repr(self, experiment):
        r = repr(experiment)
        assert "SMA-Crossover-v1" in r
        assert "CREATED" in r

    def test_feature_versions(self, experiment):
        assert experiment.feature_versions == {"sma_20": "1.0", "sma_50": "1.0"}

    def test_parameters(self, experiment):
        assert experiment.parameters == {"window_fast": 20, "window_slow": 50}

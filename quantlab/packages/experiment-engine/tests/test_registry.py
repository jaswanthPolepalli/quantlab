"""
Tests for quantlab_experiments.registry.
"""

from __future__ import annotations

import threading

import pytest

from quantlab_experiments.exceptions import (
    ExperimentAlreadyExistsException,
    ExperimentNotFoundException,
)
from quantlab_experiments.experiment import Experiment
from quantlab_experiments.registry import ExperimentRegistry
from quantlab_experiments.status import ExperimentStatus


class TestRegistryRegister:
    def test_register_advances_status(self, registry, experiment):
        registered = registry.register(experiment)
        assert registered.status == ExperimentStatus.REGISTERED

    def test_register_returns_experiment(self, registry, experiment):
        result = registry.register(experiment)
        assert result.experiment_id == experiment.experiment_id
        assert result.name == experiment.name

    def test_duplicate_raises(self, registry, experiment):
        registry.register(experiment)
        with pytest.raises(ExperimentAlreadyExistsException) as exc_info:
            registry.register(experiment)
        assert experiment.experiment_id in str(exc_info.value)

    def test_different_ids_ok(self, registry, hypothesis):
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
        registry.register(e1)
        registry.register(e2)
        assert len(registry) == 2

    def test_max_size_enforced(self, hypothesis):
        reg = ExperimentRegistry(max_size=1)
        e1 = Experiment(
            hypothesis_id=hypothesis.id,
            name="E1",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
        )
        reg.register(e1)
        e2 = Experiment(
            hypothesis_id=hypothesis.id,
            name="E2",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
        )
        with pytest.raises(ValueError, match="Registry is full"):
            reg.register(e2)


class TestRegistryGet:
    def test_get_registered(self, registry, experiment):
        registered = registry.register(experiment)
        fetched = registry.get(registered.experiment_id)
        assert fetched.experiment_id == registered.experiment_id

    def test_get_missing_raises(self, registry):
        with pytest.raises(ExperimentNotFoundException) as exc_info:
            registry.get("nonexistent-id")
        assert "nonexistent-id" in str(exc_info.value)

    def test_contains_operator(self, registry, experiment):
        registry.register(experiment)
        assert experiment.experiment_id in registry

    def test_not_contains(self, registry):
        assert "ghost-id" not in registry


class TestRegistryDelete:
    def test_delete_removes_experiment(self, registry, experiment):
        registry.register(experiment)
        registry.delete(experiment.experiment_id)
        assert len(registry) == 0

    def test_delete_missing_raises(self, registry):
        with pytest.raises(ExperimentNotFoundException):
            registry.delete("nonexistent")

    def test_delete_then_re_register(self, registry, experiment):
        registry.register(experiment)
        registry.delete(experiment.experiment_id)
        # Create fresh experiment with same ID - can't reuse frozen model
        fresh = Experiment(
            experiment_id=experiment.experiment_id,
            hypothesis_id=experiment.hypothesis_id,
            name=experiment.name,
            description=experiment.description,
            dataset_version=experiment.dataset_version,
            configuration_version=experiment.configuration_version,
            git_commit=experiment.git_commit,
        )
        registry.register(fresh)
        assert len(registry) == 1


class TestRegistryList:
    def test_list_empty(self, registry):
        assert registry.list() == []

    def test_list_all(self, registry, hypothesis):
        for i in range(3):
            e = Experiment(
                hypothesis_id=hypothesis.id,
                name=f"E{i}",
                description="d",
                dataset_version="v1",
                configuration_version="c1",
                git_commit="abc",
            )
            registry.register(e)
        results = registry.list()
        assert len(results) == 3

    def test_list_with_filter(self, registry, hypothesis):
        for i in range(3):
            e = Experiment(
                hypothesis_id=hypothesis.id,
                name=f"Experiment-{i}",
                description="d",
                dataset_version="v1",
                configuration_version="c1",
                git_commit="abc",
            )
            registry.register(e)
        results = registry.list(filter_fn=lambda e: e.name == "Experiment-1")
        assert len(results) == 1
        assert results[0].name == "Experiment-1"


class TestRegistrySearch:
    def test_search_by_name_substring(self, registry, hypothesis):
        e1 = Experiment(
            hypothesis_id=hypothesis.id,
            name="SMA-Fast",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
        )
        e2 = Experiment(
            hypothesis_id=hypothesis.id,
            name="EMA-Slow",
            description="d",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
        )
        registry.register(e1)
        registry.register(e2)
        results = registry.search(name="sma")
        assert len(results) == 1
        assert results[0].name == "SMA-Fast"

    def test_search_by_dataset_version(self, registry, hypothesis):
        e1 = Experiment(
            hypothesis_id=hypothesis.id,
            name="E1",
            description="d",
            dataset_version="v1.0",
            configuration_version="c1",
            git_commit="abc",
        )
        e2 = Experiment(
            hypothesis_id=hypothesis.id,
            name="E2",
            description="d",
            dataset_version="v2.0",
            configuration_version="c1",
            git_commit="abc",
        )
        registry.register(e1)
        registry.register(e2)
        results = registry.search(dataset_version="v2.0")
        assert len(results) == 1

    def test_search_by_status(self, registry, experiment):
        registry.register(experiment)
        results = registry.search(status=ExperimentStatus.REGISTERED)
        assert len(results) == 1

    def test_search_no_criteria_returns_all(self, registry, experiment):
        registry.register(experiment)
        results = registry.search()
        assert len(results) == 1

    def test_search_no_match(self, registry, experiment):
        registry.register(experiment)
        results = registry.search(name="nonexistent-experiment-xyz")
        assert results == []

    def test_search_multiple_criteria(self, registry, hypothesis):
        e = Experiment(
            hypothesis_id=hypothesis.id,
            name="Multi-Criteria",
            description="d",
            dataset_version="v3.0",
            configuration_version="c1",
            git_commit="abc",
        )
        registry.register(e)
        results = registry.search(name="multi", dataset_version="v3.0")
        assert len(results) == 1


class TestRegistryUpdate:
    def test_update_persists_status(self, registry, experiment):
        registered = registry.register(experiment)
        updated = registered.with_status(ExperimentStatus.QUEUED)
        registry.update(updated)
        fetched = registry.get(experiment.experiment_id)
        assert fetched.status == ExperimentStatus.QUEUED

    def test_update_missing_raises(self, registry, experiment):
        with pytest.raises(ExperimentNotFoundException):
            registry.update(experiment)


class TestRegistryThreadSafety:
    def test_concurrent_registrations(self, hypothesis):
        registry = ExperimentRegistry()
        errors: list[Exception] = []

        def register_one(n: int) -> None:
            try:
                e = Experiment(
                    hypothesis_id=hypothesis.id,
                    name=f"Thread-{n}",
                    description="d",
                    dataset_version="v1",
                    configuration_version="c1",
                    git_commit="abc",
                )
                registry.register(e)
            except Exception as exc:
                errors.append(exc)

        threads = [threading.Thread(target=register_one, args=(i,)) for i in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert not errors
        assert len(registry) == 20

    def test_repr(self, registry, experiment):
        registry.register(experiment)
        r = repr(registry)
        assert "ExperimentRegistry" in r
        assert "1" in r

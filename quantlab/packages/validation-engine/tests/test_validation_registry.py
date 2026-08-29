"""
Tests for quantlab_validation.validation_registry
"""

from __future__ import annotations

import threading

import pytest

from quantlab_validation.exceptions import (
    ValidationAlreadyExistsException,
    ValidationNotFoundException,
)
from quantlab_validation.validation import Validation
from quantlab_validation.validation_registry import ValidationRegistry
from quantlab_validation.validation_request import ValidationType
from quantlab_validation.validation_status import ValidationStatus


def _make_validation(
    experiment_id: str = "exp-001",
    evidence_id: str = "evi-001",
    validation_type: ValidationType = ValidationType.WALK_FORWARD,
) -> Validation:
    return Validation(
        request_id="req-001",
        experiment_id=experiment_id,
        evidence_id=evidence_id,
        validation_type=validation_type,
    )


class TestRegistryRegister:
    def test_register_returns_validation(self, registry: ValidationRegistry) -> None:
        v = _make_validation()
        result = registry.register(v)
        assert result == v

    def test_register_duplicate_raises(self, registry: ValidationRegistry) -> None:
        v = _make_validation()
        registry.register(v)
        with pytest.raises(ValidationAlreadyExistsException):
            registry.register(v)

    def test_register_max_size_raises(self) -> None:
        reg = ValidationRegistry(max_size=1)
        reg.register(_make_validation())
        with pytest.raises(ValueError, match="Registry is full"):
            reg.register(_make_validation())

    def test_register_increments_len(self, registry: ValidationRegistry) -> None:
        assert len(registry) == 0
        registry.register(_make_validation())
        assert len(registry) == 1

    def test_register_multiple_distinct(self, registry: ValidationRegistry) -> None:
        for _ in range(5):
            registry.register(_make_validation())
        assert len(registry) == 5


class TestRegistryGet:
    def test_get_returns_validation(
        self, registry: ValidationRegistry, validation: Validation
    ) -> None:
        registry.register(validation)
        found = registry.get(validation.validation_id)
        assert found == validation

    def test_get_missing_raises(self, registry: ValidationRegistry) -> None:
        with pytest.raises(ValidationNotFoundException):
            registry.get("does-not-exist")


class TestRegistryExists:
    def test_exists_true(self, registry: ValidationRegistry, validation: Validation) -> None:
        registry.register(validation)
        assert registry.exists(validation.validation_id) is True

    def test_exists_false(self, registry: ValidationRegistry) -> None:
        assert registry.exists("ghost-id") is False


class TestRegistryUpdate:
    def test_update_replaces_entry(
        self, registry: ValidationRegistry, validation: Validation
    ) -> None:
        registry.register(validation)
        queued = validation.with_status(ValidationStatus.QUEUED)
        registry.update(queued)
        found = registry.get(validation.validation_id)
        assert found.status == ValidationStatus.QUEUED

    def test_update_missing_raises(self, registry: ValidationRegistry) -> None:
        v = _make_validation()
        with pytest.raises(ValidationNotFoundException):
            registry.update(v)


class TestRegistryDelete:
    def test_delete_removes_entry(
        self, registry: ValidationRegistry, validation: Validation
    ) -> None:
        registry.register(validation)
        registry.delete(validation.validation_id)
        assert not registry.exists(validation.validation_id)

    def test_delete_missing_raises(self, registry: ValidationRegistry) -> None:
        with pytest.raises(ValidationNotFoundException):
            registry.delete("no-such-id")

    def test_delete_decrements_len(
        self, registry: ValidationRegistry, validation: Validation
    ) -> None:
        registry.register(validation)
        assert len(registry) == 1
        registry.delete(validation.validation_id)
        assert len(registry) == 0


class TestRegistryList:
    def test_list_all(self, registry: ValidationRegistry) -> None:
        v1 = _make_validation("exp-001")
        v2 = _make_validation("exp-002")
        registry.register(v1)
        registry.register(v2)
        all_vals = registry.list()
        assert len(all_vals) == 2

    def test_list_with_filter(self, registry: ValidationRegistry) -> None:
        v1 = _make_validation("exp-001")
        v2 = _make_validation("exp-002")
        registry.register(v1)
        registry.register(v2)
        result = registry.list(filter_fn=lambda v: v.experiment_id == "exp-001")
        assert len(result) == 1
        assert result[0].experiment_id == "exp-001"

    def test_list_empty(self, registry: ValidationRegistry) -> None:
        assert registry.list() == []


class TestRegistrySearch:
    def test_search_by_experiment_id(self, registry: ValidationRegistry) -> None:
        v1 = _make_validation("exp-A")
        v2 = _make_validation("exp-B")
        registry.register(v1)
        registry.register(v2)
        result = registry.search(experiment_id="exp-A")
        assert len(result) == 1
        assert result[0].experiment_id == "exp-A"

    def test_search_substring_match(self, registry: ValidationRegistry) -> None:
        v1 = _make_validation("experiment-long-name-001")
        registry.register(v1)
        result = registry.search(experiment_id="long-name")
        assert len(result) == 1

    def test_search_by_status(self, registry: ValidationRegistry) -> None:
        v1 = _make_validation("exp-001")
        v2 = _make_validation("exp-002")
        registry.register(v1)
        v2_queued = v2.with_status(ValidationStatus.QUEUED)
        registry.register(v2_queued)
        result = registry.search(status=ValidationStatus.CREATED)
        assert len(result) == 1

    def test_search_no_criteria_returns_all(self, registry: ValidationRegistry) -> None:
        registry.register(_make_validation("e1"))
        registry.register(_make_validation("e2"))
        assert len(registry.search()) == 2

    def test_search_no_match(self, registry: ValidationRegistry) -> None:
        registry.register(_make_validation("exp-001"))
        result = registry.search(experiment_id="nonexistent")
        assert result == []

    def test_search_none_value_field(self, registry: ValidationRegistry) -> None:
        v = _make_validation()
        registry.register(v)
        # metadata is None, search for non-None metadata should not match
        result = registry.search(metadata={"some": "dict"})
        assert result == []


class TestRegistryListByStatus:
    def test_list_by_status_created(self, registry: ValidationRegistry) -> None:
        v1 = _make_validation("e1")
        v2 = _make_validation("e2").with_status(ValidationStatus.QUEUED)
        registry.register(v1)
        registry.register(v2)
        result = registry.list_by_status(ValidationStatus.CREATED)
        assert len(result) == 1
        assert result[0].status == ValidationStatus.CREATED

    def test_list_by_status_empty(self, registry: ValidationRegistry) -> None:
        registry.register(_make_validation())
        assert registry.list_by_status(ValidationStatus.PASSED) == []


class TestRegistryListByExperiment:
    def test_list_by_experiment(self, registry: ValidationRegistry) -> None:
        v1 = _make_validation("exp-X")
        v2 = _make_validation("exp-X")
        v3 = _make_validation("exp-Y")
        registry.register(v1)
        registry.register(v2)
        registry.register(v3)
        result = registry.list_by_experiment("exp-X")
        assert len(result) == 2
        assert all(v.experiment_id == "exp-X" for v in result)


class TestRegistrySearchEdgeCases:
    def test_search_nonstring_equality(self, registry: ValidationRegistry) -> None:
        """Covers the `elif value != pattern` branch for non-string types."""
        v1 = _make_validation("exp-001")
        registry.register(v1)
        # validator_version is a str so use validation_type (StrEnum, equality check)
        result = registry.search(validation_type=ValidationType.WALK_FORWARD)
        assert len(result) == 1

    def test_search_none_pattern_with_none_value(self, registry: ValidationRegistry) -> None:
        """Covers: value is None and pattern is None (equality path)."""
        v = _make_validation()
        registry.register(v)
        # started_at is None; searching for None value
        result = registry.search(started_at=None)
        assert len(result) == 1


class TestRegistryContains:
    def test_contains_true(self, registry: ValidationRegistry, validation: Validation) -> None:
        registry.register(validation)
        assert validation.validation_id in registry

    def test_contains_false(self, registry: ValidationRegistry) -> None:
        assert "ghost" not in registry


class TestRegistryRepr:
    def test_repr(self, registry: ValidationRegistry) -> None:
        r = repr(registry)
        assert "ValidationRegistry" in r
        assert "0" in r

    def test_repr_with_entries(self, registry: ValidationRegistry, validation: Validation) -> None:
        registry.register(validation)
        r = repr(registry)
        assert "1" in r


class TestRegistryThreadSafety:
    def test_concurrent_register(self) -> None:
        registry = ValidationRegistry()
        errors: list[Exception] = []
        validations = [_make_validation() for _ in range(20)]

        def _register(v: Validation) -> None:
            try:
                registry.register(v)
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=_register, args=(v,)) for v in validations]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        assert len(registry) == 20

    def test_concurrent_get_after_register(self) -> None:
        registry = ValidationRegistry()
        v = _make_validation()
        registry.register(v)
        results: list[Validation] = []
        errors: list[Exception] = []

        def _get() -> None:
            try:
                results.append(registry.get(v.validation_id))
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=_get) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        assert len(results) == 20
        assert all(r.validation_id == v.validation_id for r in results)

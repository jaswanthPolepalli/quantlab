"""
Shared pytest fixtures for the Validation Engine test suite.
"""

from __future__ import annotations

from datetime import timedelta

import pytest

from quantlab_validation.validation import Validation
from quantlab_validation.validation_metadata import ValidationMetadata
from quantlab_validation.validation_registry import ValidationRegistry
from quantlab_validation.validation_request import ValidationRequest, ValidationType
from quantlab_validation.validation_result import ValidationResult
from quantlab_validation.validation_status import ValidationStatus

# ---------------------------------------------------------------------------
# Primitive fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def experiment_id() -> str:
    return "exp-fixture-001"


@pytest.fixture()
def evidence_id() -> str:
    return "evi-fixture-001"


@pytest.fixture()
def request_id() -> str:
    return "req-fixture-001"


@pytest.fixture()
def validation_id() -> str:
    return "val-fixture-001"


# ---------------------------------------------------------------------------
# ValidationRequest fixture
# ---------------------------------------------------------------------------


@pytest.fixture()
def validation_request(experiment_id: str, evidence_id: str) -> ValidationRequest:
    return ValidationRequest(
        experiment_id=experiment_id,
        evidence_id=evidence_id,
        validation_type=ValidationType.WALK_FORWARD,
        requested_by="researcher@quantlab.io",
        parameters={"window": 252, "step": 21},
        notes="Fixture request",
    )


# ---------------------------------------------------------------------------
# ValidationMetadata fixture
# ---------------------------------------------------------------------------


@pytest.fixture()
def validation_metadata() -> ValidationMetadata:
    return ValidationMetadata.capture(
        dataset_version="v1.0",
        configuration_version="cfg-1.0",
        git_commit="abc1234",
        feature_versions={"sma": "v1"},
        execution_environment="ci",
        duration=timedelta(seconds=42),
    )


# ---------------------------------------------------------------------------
# Validation fixture
# ---------------------------------------------------------------------------


@pytest.fixture()
def validation(validation_request: ValidationRequest) -> Validation:
    return Validation(
        request_id=validation_request.request_id,
        experiment_id=validation_request.experiment_id,
        evidence_id=validation_request.evidence_id,
        validation_type=validation_request.validation_type,
    )


# ---------------------------------------------------------------------------
# ValidationResult fixture
# ---------------------------------------------------------------------------


@pytest.fixture()
def passed_result(validation: Validation) -> ValidationResult:
    return ValidationResult(
        validation_id=validation.validation_id,
        overall_status=ValidationStatus.PASSED,
        confidence_score=0.92,
        warnings=("Minor data gap detected",),
        errors=(),
        metrics={"sharpe_ratio": 1.42, "max_drawdown": -0.08},
        recommendations=("Review data gap at 2023-06-15",),
        artifacts={"report": "/reports/val-001.html"},
        summary="Walk-forward validation passed with high confidence.",
    )


@pytest.fixture()
def failed_result(validation: Validation) -> ValidationResult:
    return ValidationResult(
        validation_id=validation.validation_id,
        overall_status=ValidationStatus.FAILED,
        confidence_score=0.1,
        warnings=(),
        errors=("Insufficient data coverage",),
        metrics={},
        recommendations=("Extend dataset to at least 3 years",),
        artifacts={},
        summary="Validation failed: insufficient coverage.",
    )


# ---------------------------------------------------------------------------
# Registry fixture
# ---------------------------------------------------------------------------


@pytest.fixture()
def registry() -> ValidationRegistry:
    return ValidationRegistry()

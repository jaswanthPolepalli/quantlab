"""
quantlab_validation
====================
QuantLab Validation Engine – public API surface.

This package provides the domain model for scientific validation within
the QuantLab research platform.  It supports walk-forward, time-series,
cross, bias-detection, confidence, and custom validation strategies as
pure domain objects without implementing any statistical algorithms.

Quick start
-----------
::

    from quantlab_validation import (
        Validation,
        ValidationRequest,
        ValidationResult,
        ValidationMetadata,
        ValidationRegistry,
        ValidationStatus,
        ValidationType,
    )
    from kernel.events import EventDispatcher

    dispatcher = EventDispatcher()
    registry = ValidationRegistry()

    request = ValidationRequest(
        experiment_id="exp-001",
        evidence_id="evi-001",
        validation_type=ValidationType.WALK_FORWARD,
        requested_by="researcher@quantlab.io",
        parameters={"window": 252, "step": 21},
    )

    validation = Validation(
        request_id=request.request_id,
        experiment_id=request.experiment_id,
        evidence_id=request.evidence_id,
        validation_type=request.validation_type,
    )
    registry.register(validation)

See ``README.md`` for full documentation and architecture details.
"""

from __future__ import annotations

from quantlab_validation.exceptions import (
    DuplicateRequestException,
    InvalidValidationException,
    InvalidValidationTransitionException,
    ValidationAlreadyExistsException,
    ValidationEngineException,
    ValidationNotFoundException,
    ValidationRegistryException,
    ValidationRequestException,
)
from quantlab_validation.validation import Validation
from quantlab_validation.validation_metadata import ValidationMetadata
from quantlab_validation.validation_registry import ValidationRegistry
from quantlab_validation.validation_request import ValidationRequest, ValidationType
from quantlab_validation.validation_result import ValidationResult
from quantlab_validation.validation_status import (
    ValidationStatus,
    allowed_transitions,
    validate_status_transition,
)
from quantlab_validation.validation_version import __version__, __version_info__

__all__ = [
    # Exceptions
    "DuplicateRequestException",
    "InvalidValidationException",
    "InvalidValidationTransitionException",
    # Core domain
    "Validation",
    "ValidationAlreadyExistsException",
    "ValidationEngineException",
    # Metadata
    "ValidationMetadata",
    "ValidationNotFoundException",
    # Registry
    "ValidationRegistry",
    "ValidationRegistryException",
    # Request
    "ValidationRequest",
    "ValidationRequestException",
    # Result
    "ValidationResult",
    # Status
    "ValidationStatus",
    "ValidationType",
    # Version
    "__version__",
    "__version_info__",
    "allowed_transitions",
    "validate_status_transition",
]

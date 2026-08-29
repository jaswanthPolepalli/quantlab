"""
quantlab_validation.exceptions
================================
All domain exceptions for the Validation Engine.

Hierarchy
---------
ValidationEngineException
├── ValidationAlreadyExistsException
├── ValidationNotFoundException
├── InvalidValidationException
├── InvalidValidationTransitionException
├── ValidationRequestException
│   └── DuplicateRequestException
└── ValidationRegistryException
"""

from __future__ import annotations


class ValidationEngineException(Exception):
    """Base exception for all Validation Engine errors."""

    def __init__(self, message: str, *, validation_id: str | None = None) -> None:
        super().__init__(message)
        self.validation_id = validation_id
        self.message = message

    def __str__(self) -> str:
        if self.validation_id:
            return f"[validation_id={self.validation_id}] {self.message}"
        return self.message


class ValidationAlreadyExistsException(ValidationEngineException):
    """Raised when attempting to register a validation with a duplicate ID."""

    def __init__(self, validation_id: str) -> None:
        super().__init__(
            f"Validation already registered: {validation_id!r}",
            validation_id=validation_id,
        )


class ValidationNotFoundException(ValidationEngineException):
    """Raised when a requested validation is not found in the registry."""

    def __init__(self, validation_id: str) -> None:
        super().__init__(
            f"Validation not found: {validation_id!r}",
            validation_id=validation_id,
        )


class InvalidValidationException(ValidationEngineException):
    """Raised when a validation definition fails structural validation."""

    def __init__(self, message: str, *, validation_id: str | None = None) -> None:
        super().__init__(message, validation_id=validation_id)


class InvalidValidationTransitionException(ValidationEngineException):
    """Raised when an illegal status transition is attempted."""

    def __init__(self, from_status: str, to_status: str, validation_id: str) -> None:
        super().__init__(
            f"Illegal status transition {from_status!r} → {to_status!r}",
            validation_id=validation_id,
        )
        self.from_status = from_status
        self.to_status = to_status


class ValidationRequestException(ValidationEngineException):
    """Base exception for validation request errors."""

    def __init__(self, message: str, *, validation_id: str | None = None) -> None:
        super().__init__(message, validation_id=validation_id)


class DuplicateRequestException(ValidationRequestException):
    """Raised when a duplicate validation request is submitted."""

    def __init__(self, request_id: str) -> None:
        super().__init__(
            f"Duplicate validation request: {request_id!r}",
        )
        self.request_id = request_id


class ValidationRegistryException(ValidationEngineException):
    """Raised for general registry-level errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)

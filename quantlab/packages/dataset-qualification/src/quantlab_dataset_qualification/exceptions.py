"""
quantlab_dataset_qualification.exceptions
==========================================
Domain exceptions for the Dataset Qualification Framework.
"""

from __future__ import annotations


class DatasetQualificationException(Exception):
    """Base exception for all dataset qualification errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.message!r})"


class QualificationConfigurationException(DatasetQualificationException):
    """Raised when the qualification configuration is invalid."""


class InsufficientDataException(DatasetQualificationException):
    """Raised when the dataset is too small to qualify at all."""


class MissingRequiredColumnsException(DatasetQualificationException):
    """Raised when required columns are absent from the dataset."""

    def __init__(self, missing: list[str]) -> None:
        super().__init__(f"Missing required columns: {missing}")
        self.missing = missing

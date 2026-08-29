"""
quantlab_data_loader.exceptions
================================
Domain exceptions for the data-loader package.

All exceptions inherit from :class:`DataLoaderException` so callers can
catch the entire subsystem with a single handler.
"""

from __future__ import annotations


class DataLoaderException(Exception):
    """Base exception for all data-loader errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __str__(self) -> str:
        return self.message


class SchemaValidationException(DataLoaderException):
    """Raised when the CSV file is missing the expected column set."""

    def __init__(self, missing: list[str], found: list[str]) -> None:
        self.missing = missing
        self.found = found
        super().__init__(
            f"Schema validation failed. Missing required columns: {missing}. "
            f"Found: {found}."
        )


class MissingColumnsException(DataLoaderException):
    """Raised when required columns are present but entirely empty/null."""

    def __init__(self, columns: list[str]) -> None:
        self.columns = columns
        super().__init__(
            f"Required columns are entirely null/empty: {columns}."
        )

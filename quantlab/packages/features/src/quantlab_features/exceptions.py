"""
quantlab_features.exceptions
============================
Domain exceptions for the features package.
"""

from __future__ import annotations


class FeatureException(Exception):
    """Base exception for all feature-computation errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __str__(self) -> str:
        return self.message


class InsufficientDataException(FeatureException):
    """Raised when the dataframe has fewer rows than the SMA window."""

    def __init__(self, rows: int, window: int) -> None:
        self.rows = rows
        self.window = window
        super().__init__(
            f"Insufficient data: {rows} row(s) provided but window={window} requires "
            f"at least {window} row(s) to produce any non-NaN value."
        )

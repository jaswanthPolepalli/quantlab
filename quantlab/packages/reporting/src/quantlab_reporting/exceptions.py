"""
quantlab_reporting.exceptions
==============================
Domain exceptions for the reporting package.
"""

from __future__ import annotations


class ReportException(Exception):
    """Base exception for all reporting errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __str__(self) -> str:
        return self.message

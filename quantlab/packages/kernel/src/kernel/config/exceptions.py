"""
kernel.config.exceptions
========================
Hierarchy of typed exceptions raised by the configuration subsystem.

All exceptions derive from :class:`ConfigurationException` so callers can
catch the base class for a broad guard or a specific subclass for fine-grained
error handling.
"""

from __future__ import annotations


class ConfigurationException(Exception):
    """Base class for all configuration-related errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.message!r})"


class MissingConfigurationException(ConfigurationException):
    """
    Raised when a required configuration key is absent from every source
    (environment variables, .env files, and defaults).
    """

    def __init__(self, key: str) -> None:
        super().__init__(f"Required configuration key is missing: '{key}'")
        self.key = key


class InvalidConfigurationException(ConfigurationException):
    """
    Raised when a configuration value fails type or semantic validation.

    Attributes
    ----------
    key:
        The configuration field that failed validation.
    reason:
        Human-readable explanation of the failure.
    """

    def __init__(self, key: str, reason: str) -> None:
        super().__init__(f"Invalid value for configuration key '{key}': {reason}")
        self.key = key
        self.reason = reason

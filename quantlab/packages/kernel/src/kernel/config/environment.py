"""
kernel.config.environment
=========================
Environment enumeration used across the configuration subsystem.

Keeping the enumeration in its own module prevents circular imports
between :mod:`kernel.config.base` and :mod:`kernel.config.metadata`.
"""

from __future__ import annotations

from enum import StrEnum


class Environment(StrEnum):
    """
    Recognised deployment environments.

    Values are lowercase strings so they round-trip cleanly through
    environment variables and JSON serialisation.
    """

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TEST = "test"

    @classmethod
    def _missing_(cls, value: object) -> None:
        """Return ``None`` to let Pydantic surface a friendly validation error."""
        return None

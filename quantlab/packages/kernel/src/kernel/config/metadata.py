"""
kernel.config.metadata
======================
Immutable snapshot of *how* and *when* the configuration was loaded.

:class:`ConfigurationMetadata` is attached to every :class:`KernelConfig`
instance so operators and diagnostics tools can answer provenance questions
without inspecting the runtime environment themselves.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from kernel.config.environment import Environment


class ConfigurationMetadata(BaseModel):
    """
    Read-only provenance record attached to a loaded configuration.

    Attributes
    ----------
    config_version:
        Semantic version of the configuration schema (not the application).
    loaded_at:
        UTC timestamp recorded the moment the configuration was assembled.
    sources:
        Ordered list of sources that were consulted, from lowest to highest
        precedence (e.g. ``["defaults", ".env", ".env.local", "environment"]``).
    environment:
        The resolved :class:`~kernel.config.environment.Environment` value.
    """

    model_config = {"frozen": True}

    config_version: str = Field(
        default="1.0.0",
        description="Semantic version of the configuration schema.",
    )
    loaded_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        description="UTC timestamp when the configuration was loaded.",
    )
    sources: list[Literal["defaults", ".env", ".env.local", "environment"]] = Field(
        default_factory=list,
        description="Sources consulted, ordered from lowest to highest precedence.",
    )
    environment: Environment = Field(
        description="Resolved deployment environment.",
    )

    @field_validator("config_version")
    @classmethod
    def _validate_semver(cls, v: str) -> str:
        parts = v.split(".")
        if len(parts) != 3 or not all(p.isdigit() for p in parts):
            raise ValueError(f"config_version must be a semver string (X.Y.Z), got {v!r}")
        return v

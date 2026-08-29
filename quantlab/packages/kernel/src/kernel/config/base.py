"""
kernel.config.base
==================
Strongly-typed, immutable base configuration model.

:class:`KernelConfig` is a frozen Pydantic model that represents the
complete, validated configuration for a kernel consumer.  Every field
carries an explicit type annotation, a default where sensible, and a
descriptive ``Field`` declaration so that downstream introspection tools
and documentation generators can surface metadata without reading source.

Design decisions
----------------
* ``model_config = {"frozen": True}`` makes instances immutable at the
  Pydantic level - attempts to mutate a field raise ``ValidationError``.
* All validation logic lives in field validators so that error messages
  remain field-scoped and friendly.
* No QuantLab business logic belongs here.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, Field, field_validator

from kernel.config.environment import Environment
from kernel.config.exceptions import InvalidConfigurationException
from kernel.config.metadata import ConfigurationMetadata

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_VALID_LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})

_VALID_TIMEZONES: frozenset[str] | None = None  # lazy-loaded on first use


def _get_valid_timezones() -> frozenset[str]:
    global _VALID_TIMEZONES
    if _VALID_TIMEZONES is None:
        try:
            import zoneinfo

            _VALID_TIMEZONES = frozenset(zoneinfo.available_timezones())
        except Exception:
            # Fallback: accept any non-empty string when zoneinfo is unavailable.
            _VALID_TIMEZONES = frozenset()
    return _VALID_TIMEZONES


# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------


class KernelConfig(BaseModel):
    """
    Validated, immutable kernel configuration.

    Parameters
    ----------
    version:
        Application version string (semver).
    environment:
        Deployment environment.  Defaults to ``development``.
    app_name:
        Human-readable application name.  Must be non-empty.
    debug:
        Enable debug mode.  Should be ``False`` in production.
    timezone:
        IANA timezone identifier (e.g. ``"UTC"``, ``"America/New_York"``).
    log_level:
        Standard Python log level name.  Case-insensitive on input,
        stored upper-cased.
    metadata:
        Provenance record injected by the loader.  Not sourced from env.
    """

    model_config = {"frozen": True}

    # -- Core fields --------------------------------------------------------
    version: Annotated[str, Field(description="Application semver version string.")] = "0.1.0"

    environment: Annotated[
        Environment,
        Field(description="Deployment environment."),
    ] = Environment.DEVELOPMENT

    app_name: Annotated[
        str,
        Field(min_length=1, description="Human-readable application name."),
    ] = "QuantLab"

    debug: Annotated[
        bool,
        Field(description="Enable debug mode.  Must be False in production."),
    ] = False

    timezone: Annotated[
        str,
        Field(min_length=1, description="IANA timezone identifier."),
    ] = "UTC"

    log_level: Annotated[
        str,
        Field(description="Standard Python log level name."),
    ] = "INFO"

    # -- Metadata (injected by loader, never from env vars) -----------------
    metadata: Annotated[
        ConfigurationMetadata | None,
        Field(default=None, description="Provenance record injected by the loader."),
    ] = None

    # -- Validators ---------------------------------------------------------

    @field_validator("log_level", mode="before")
    @classmethod
    def _normalise_log_level(cls, v: object) -> str:
        normalised = str(v).upper()
        if normalised not in _VALID_LOG_LEVELS:
            raise ValueError(f"log_level must be one of {sorted(_VALID_LOG_LEVELS)}, got {v!r}")
        return normalised

    @field_validator("timezone")
    @classmethod
    def _validate_timezone(cls, v: str) -> str:
        valid = _get_valid_timezones()
        if valid and v not in valid:
            raise ValueError(f"timezone {v!r} is not a recognised IANA timezone identifier.")
        return v

    @field_validator("version")
    @classmethod
    def _validate_version(cls, v: str) -> str:
        parts = v.split(".")
        if len(parts) != 3 or not all(p.isdigit() for p in parts):
            raise ValueError(f"version must be a semver string (X.Y.Z), got {v!r}")
        return v

    # -- Public helpers -----------------------------------------------------

    def to_dict(self) -> dict[str, object]:
        """Return a plain dictionary representation of this configuration.

        The ``metadata`` field is serialised as a nested dictionary.
        Enum values are converted to their string representations.
        """
        data: dict[str, object] = {
            "version": self.version,
            "environment": self.environment.value,
            "app_name": self.app_name,
            "debug": self.debug,
            "timezone": self.timezone,
            "log_level": self.log_level,
        }
        if self.metadata is not None:
            data["metadata"] = {
                "config_version": self.metadata.config_version,
                "loaded_at": self.metadata.loaded_at.isoformat(),
                "sources": list(self.metadata.sources),
                "environment": self.metadata.environment.value,
            }
        else:
            data["metadata"] = None
        return data

    def export(self) -> dict[str, object]:
        """Alias for :meth:`to_dict`.

        Provided so the public API surface matches the specification
        (``config.export()``).
        """
        return self.to_dict()

    @classmethod
    def _raise_invalid(cls, key: str, reason: str) -> None:
        """Convenience wrapper - raises :class:`InvalidConfigurationException`."""
        raise InvalidConfigurationException(key, reason)

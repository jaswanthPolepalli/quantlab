"""
kernel.config.loader
====================
Responsible for discovering and merging configuration sources.

Precedence (highest wins)
-------------------------
1. Environment variables (``os.environ``)
2. ``.env.local``   - local developer overrides, never committed
3. ``.env``         - shared baseline, committed without secrets
4. Defaults         - hard-coded :class:`~kernel.config.base.KernelConfig` defaults

The loader purposefully does **not** cache results itself; caching and
singleton semantics are owned by :mod:`kernel.config.validator` and
:func:`kernel.config.load_config`.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

from dotenv import dotenv_values

from kernel.config.environment import Environment
from kernel.config.exceptions import MissingConfigurationException
from kernel.config.metadata import ConfigurationMetadata

# Keys that are intentionally not sourced from environment variables.
_NON_ENV_KEYS: frozenset[str] = frozenset({"metadata"})

# Mapping from environment-variable name to KernelConfig field name.
_ENV_MAP: dict[str, str] = {
    "KERNEL_VERSION": "version",
    "KERNEL_ENVIRONMENT": "environment",
    "KERNEL_APP_NAME": "app_name",
    "KERNEL_DEBUG": "debug",
    "KERNEL_TIMEZONE": "timezone",
    "KERNEL_LOG_LEVEL": "log_level",
    # Legacy / alternative prefixes kept for compatibility
    "QUANTLAB_ENVIRONMENT": "environment",
    "QUANTLAB_DEBUG": "debug",
    "QUANTLAB_LOG_LEVEL": "log_level",
}

SourceLabel = Literal["defaults", ".env", ".env.local", "environment"]


class ConfigLoader:
    """
    Merges configuration from all sources and returns a raw value dict
    together with a list of source labels that contributed values.

    Parameters
    ----------
    env_file:
        Path to the ``.env`` file.  Defaults to ``.env`` in the current
        working directory.
    env_local_file:
        Path to the ``.env.local`` file.  Defaults to ``.env.local`` in
        the current working directory.
    """

    def __init__(
        self,
        env_file: Path | None = None,
        env_local_file: Path | None = None,
    ) -> None:
        self._env_file = env_file or Path(".env")
        self._env_local_file = env_local_file or Path(".env.local")

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def load(self) -> tuple[dict[str, object], list[SourceLabel]]:
        """
        Collect and merge all configuration sources.

        Returns
        -------
        values:
            Merged key/value mapping ready to be passed to
            :class:`~kernel.config.base.KernelConfig`.
        sources:
            Ordered list (lowest to highest precedence) of the sources that
            contributed at least one value.
        """
        merged: dict[str, object] = {}
        active_sources: list[SourceLabel] = ["defaults"]

        # Layer 1 - .env  (lowest precedence file)
        dot_env = self._read_dot_env(self._env_file)
        if dot_env:
            merged.update(dot_env)
            active_sources.append(".env")

        # Layer 2 - .env.local  (overrides .env)
        dot_env_local = self._read_dot_env(self._env_local_file)
        if dot_env_local:
            merged.update(dot_env_local)
            active_sources.append(".env.local")

        # Layer 3 - environment variables  (highest precedence)
        env_overrides = self._read_environment()
        if env_overrides:
            merged.update(env_overrides)
            if "environment" not in active_sources or active_sources[-1] != "environment":
                active_sources.append("environment")

        return merged, active_sources

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _read_dot_env(self, path: Path) -> dict[str, object]:
        """Parse a dotenv file and translate keys to field names."""
        if not path.exists():
            return {}
        raw = dotenv_values(path)
        return self._translate(raw)

    def _read_environment(self) -> dict[str, object]:
        """Read the process environment and translate known keys."""
        raw = {k: v for k, v in os.environ.items() if k in _ENV_MAP}
        return self._translate(raw)

    @staticmethod
    def _translate(raw: dict[str, str | None]) -> dict[str, object]:
        """
        Map environment-variable names to :class:`~kernel.config.base.KernelConfig`
        field names and coerce boolean strings.
        """
        result: dict[str, object] = {}
        for env_key, value in raw.items():
            field = _ENV_MAP.get(env_key)
            if field is None or value is None:
                continue
            result[field] = _coerce(field, value)
        return result

    @staticmethod
    def build_metadata(
        sources: list[SourceLabel],
        environment: Environment,
    ) -> ConfigurationMetadata:
        """Construct the provenance :class:`~kernel.config.metadata.ConfigurationMetadata`."""
        return ConfigurationMetadata(
            sources=sources,  # type: ignore[arg-type]
            environment=environment,
        )

    @staticmethod
    def assert_required(values: dict[str, object], required_keys: list[str]) -> None:
        """
        Verify that each key in *required_keys* is present in *values*.

        Raises
        ------
        MissingConfigurationException
            When a required key is absent.
        """
        for key in required_keys:
            if key not in values:
                raise MissingConfigurationException(key)


# ---------------------------------------------------------------------------
# Module-level helpers
# ---------------------------------------------------------------------------


def _coerce(field: str, value: str) -> object:
    """
    Apply lightweight type coercion for known boolean fields so that Pydantic
    receives a ``bool`` rather than a raw string such as ``"true"``.
    """
    if field == "debug":
        return value.strip().lower() in {"true", "1", "yes"}
    return value

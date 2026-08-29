"""
kernel.config
=============
Public API for the QuantLab Kernel configuration subsystem.

Usage
-----
::

    from kernel.config import load_config

    config = load_config()
    print(config.environment)
    print(config.log_level)

Singleton semantics
-------------------
:func:`load_config` returns the same :class:`KernelConfig` instance on
every call after the first load.  Call :func:`reload_config` to discard
the cached instance and re-read all sources.

Thread safety
-------------
The module-level singleton is guarded by a :class:`threading.Lock` so that
concurrent first-calls converge on a single instance.
"""

from __future__ import annotations

import threading
from typing import TYPE_CHECKING

from kernel.config.base import KernelConfig
from kernel.config.environment import Environment
from kernel.config.exceptions import (
    ConfigurationException,
    InvalidConfigurationException,
    MissingConfigurationException,
)
from kernel.config.loader import ConfigLoader
from kernel.config.metadata import ConfigurationMetadata
from kernel.config.validator import ConfigValidator

if TYPE_CHECKING:
    from pathlib import Path

__all__ = [
    "ConfigurationException",
    "ConfigurationMetadata",
    "Environment",
    "InvalidConfigurationException",
    "KernelConfig",
    "MissingConfigurationException",
    "load_config",
    "reload_config",
    "validate",
]

# ---------------------------------------------------------------------------
# Module-level singleton state
# ---------------------------------------------------------------------------

_lock: threading.Lock = threading.Lock()
_instance: KernelConfig | None = None

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def load_config(
    *,
    env_file: Path | None = None,
    env_local_file: Path | None = None,
    force_reload: bool = False,
) -> KernelConfig:
    """
    Load and return the kernel configuration singleton.

    On the first call the configuration is assembled from all sources
    (environment variables, ``.env.local``, ``.env``, defaults) in order of
    decreasing precedence, validated, and cached.  Subsequent calls return
    the cached instance without re-reading any sources.

    Parameters
    ----------
    env_file:
        Custom path to the ``.env`` file.  Defaults to ``.env`` in the
        current working directory.
    env_local_file:
        Custom path to the ``.env.local`` file.  Defaults to ``.env.local``
        in the current working directory.
    force_reload:
        When ``True``, behaves exactly like :func:`reload_config` -
        discards any cached instance and re-loads from all sources.

    Returns
    -------
    KernelConfig
        Frozen, validated configuration instance.
    """
    global _instance

    if force_reload:
        return reload_config(env_file=env_file, env_local_file=env_local_file)

    if _instance is not None:
        return _instance

    with _lock:
        # Double-checked locking: another thread may have populated the
        # instance while we waited for the lock.
        if _instance is not None:
            return _instance

        _instance = _build(env_file=env_file, env_local_file=env_local_file)

    return _instance


def reload_config(
    *,
    env_file: Path | None = None,
    env_local_file: Path | None = None,
) -> KernelConfig:
    """
    Discard the cached configuration and reload from all sources.

    This is intended for use in tests and in long-running processes
    that support dynamic reconfiguration (e.g. after receiving a SIGHUP).

    Returns
    -------
    KernelConfig
        A freshly constructed, frozen configuration instance.
    """
    global _instance

    with _lock:
        _instance = _build(env_file=env_file, env_local_file=env_local_file)

    return _instance


def validate(config: KernelConfig) -> bool:
    """
    Run semantic validation on an already-loaded :class:`KernelConfig`.

    Returns ``True`` when the configuration is consistent.

    Raises
    ------
    InvalidConfigurationException
        When semantic constraints are violated.
    """
    return ConfigValidator().validate_config(config)


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------


def _build(
    env_file: Path | None,
    env_local_file: Path | None,
) -> KernelConfig:
    """Load, merge and validate all configuration sources."""
    loader = ConfigLoader(env_file=env_file, env_local_file=env_local_file)
    values, sources = loader.load()
    return ConfigValidator().validate(values, sources)

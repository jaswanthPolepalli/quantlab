"""
Shared pytest fixtures for the kernel.config test suite.
"""

from __future__ import annotations

import os
from collections.abc import Generator
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _reset_singleton() -> None:
    """Force the config singleton back to None between tests."""
    import kernel.config as cfg_module

    with cfg_module._lock:
        cfg_module._instance = None


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def reset_singleton() -> Generator[None]:
    """Reset the config singleton before and after every test."""
    _reset_singleton()
    yield
    _reset_singleton()


@pytest.fixture()
def clean_env(monkeypatch: pytest.MonkeyPatch) -> Generator[None]:
    """
    Remove all KERNEL_* and QUANTLAB_* environment variables for the duration
    of a test so that the host environment cannot bleed into assertions.
    """
    keys_to_remove = [k for k in os.environ if k.startswith(("KERNEL_", "QUANTLAB_"))]
    for key in keys_to_remove:
        monkeypatch.delenv(key, raising=False)
    yield


@pytest.fixture()
def tmp_env_file(tmp_path: Path) -> Path:
    """Return a writable ``.env`` file path inside a temp directory."""
    return tmp_path / ".env"


@pytest.fixture()
def tmp_env_local_file(tmp_path: Path) -> Path:
    """Return a writable ``.env.local`` file path inside a temp directory."""
    return tmp_path / ".env.local"

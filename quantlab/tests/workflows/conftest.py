"""
Shared fixtures for workflow configuration tests.
Installs PyYAML into the test environment if not present.
"""

from __future__ import annotations

import subprocess
import sys

import pytest


def pytest_configure(config: pytest.Config) -> None:
    """Ensure PyYAML is available before tests run."""
    try:
        import yaml  # noqa: F401
    except ImportError:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "pyyaml", "--quiet"]
        )

"""
quantlab_experiments.metadata
==============================
Execution environment metadata captured automatically for every experiment.

All fields are recorded at experiment-start time to guarantee
reproducibility across different machines and environments.
"""

from __future__ import annotations

import platform
import sys
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field


class EnvironmentMetadata(BaseModel):
    """Snapshot of the execution environment at experiment start."""

    model_config = {"frozen": True}

    python_version: str = Field(description="Full Python interpreter version string.")
    python_implementation: str = Field(description="CPython, PyPy, etc.")
    platform_system: str = Field(description="Operating system name (Linux, Darwin, Windows).")
    platform_release: str = Field(description="OS release identifier.")
    platform_machine: str = Field(description="Machine hardware type (x86_64, arm64, etc.).")
    platform_node: str = Field(description="Hostname of the executing machine.")
    captured_at: datetime = Field(description="UTC timestamp when this snapshot was taken.")

    @classmethod
    def capture(cls) -> "EnvironmentMetadata":
        """Capture the current execution environment."""
        return cls(
            python_version=sys.version,
            python_implementation=platform.python_implementation(),
            platform_system=platform.system(),
            platform_release=platform.release(),
            platform_machine=platform.machine(),
            platform_node=platform.node(),
            captured_at=datetime.now(tz=UTC),
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        data = self.model_dump()
        data["captured_at"] = self.captured_at.isoformat()
        return data

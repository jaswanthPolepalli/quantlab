"""
quantlab_evidence.metadata
===========================
Evidence metadata helpers.

EnvironmentSnapshot captures the runtime environment at the time evidence
is recorded, enabling future reproducibility audits without needing a
full experiment re-run.
"""

from __future__ import annotations

import platform as _platform
import sys
from typing import Any

from pydantic import BaseModel, Field


def _get_platform() -> str:
    return _platform.platform()


def _get_node() -> str:
    return _platform.node()


class EnvironmentSnapshot(BaseModel):
    """Snapshot of the runtime environment when evidence was recorded.

    Attributes
    ----------
    python_version:
        The Python interpreter version string (e.g. ``"3.13.0"``).
    platform:
        OS / platform descriptor string.
    hostname:
        Machine hostname (useful for audit trails).
    extra:
        Arbitrary additional key/value pairs for custom environment data.
    """

    model_config = {"frozen": True}

    python_version: str = Field(default_factory=lambda: sys.version)
    platform: str = Field(default_factory=_get_platform)
    hostname: str = Field(default_factory=_get_node)
    extra: dict[str, Any] = Field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        return {
            "python_version": self.python_version,
            "platform": self.platform,
            "hostname": self.hostname,
            "extra": self.extra,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "EnvironmentSnapshot":
        """Deserialise from a plain dictionary."""
        return cls(
            python_version=data.get("python_version", sys.version),
            platform=data.get("platform", _get_platform()),
            hostname=data.get("hostname", _get_node()),
            extra=data.get("extra", {}),
        )

    @classmethod
    def capture(cls, **extra: Any) -> "EnvironmentSnapshot":
        """Capture the *current* environment, optionally adding extra fields."""
        return cls(extra=extra)

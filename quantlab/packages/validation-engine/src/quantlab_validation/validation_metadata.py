"""
quantlab_validation.validation_metadata
=========================================
ValidationMetadata domain model.

Captures full reproducibility context for a validation run: dataset and
feature versions, configuration snapshot, git state, Python runtime, host
platform, and execution environment classification.

This record is attached to every :class:`~quantlab_validation.validation.Validation`
and is immutable after creation.
"""

from __future__ import annotations

import sys
from datetime import timedelta
from typing import Any

from pydantic import BaseModel, Field


class ValidationMetadata(BaseModel):
    """Immutable snapshot of the reproducibility context for a validation run.

    Attributes
    ----------
    dataset_version:
        Pinned dataset version identifier used during the validated experiment.
    feature_versions:
        Mapping of feature-set name → version string.
    configuration_version:
        Version identifier of the configuration snapshot in effect.
    git_commit:
        Git commit SHA of the codebase at validation time.
    python_version:
        Full Python interpreter version string.
    platform:
        Operating-system platform string (e.g. ``"linux"``, ``"darwin"``).
    execution_environment:
        Deployment classification (e.g. ``"local"``, ``"ci"``, ``"cloud"``).
    duration:
        Wall-clock duration of the validation run.  ``None`` before completion.
    """

    model_config = {"frozen": True}

    dataset_version: str = Field(min_length=1)
    feature_versions: dict[str, str] = Field(default_factory=dict)
    configuration_version: str = Field(min_length=1)
    git_commit: str = Field(min_length=1)
    python_version: str = Field(default_factory=lambda: sys.version)
    platform: str = Field(default_factory=lambda: sys.platform)
    execution_environment: str = Field(default="local", min_length=1)
    duration: timedelta | None = Field(default=None)

    @classmethod
    def capture(
        cls,
        *,
        dataset_version: str,
        configuration_version: str,
        git_commit: str,
        feature_versions: dict[str, str] | None = None,
        execution_environment: str = "local",
        duration: timedelta | None = None,
    ) -> ValidationMetadata:
        """Capture a metadata snapshot from the current runtime environment.

        Parameters
        ----------
        dataset_version:
            Pinned version of the dataset used.
        configuration_version:
            Version of the active configuration.
        git_commit:
            Current git commit SHA.
        feature_versions:
            Optional mapping of feature-set versions.
        execution_environment:
            Deployment context label.
        duration:
            Optional wall-clock duration of the run.

        Returns
        -------
        ValidationMetadata
            A fully populated, immutable metadata snapshot.
        """
        return cls(
            dataset_version=dataset_version,
            feature_versions=feature_versions or {},
            configuration_version=configuration_version,
            git_commit=git_commit,
            python_version=sys.version,
            platform=sys.platform,
            execution_environment=execution_environment,
            duration=duration,
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        data = self.model_dump()
        if self.duration is not None:
            data["duration"] = self.duration.total_seconds()
        return data

    def with_duration(self, duration: timedelta) -> ValidationMetadata:
        """Return a new ValidationMetadata with *duration* populated."""
        return self.model_copy(update={"duration": duration})

    def __repr__(self) -> str:
        return (
            f"ValidationMetadata("
            f"dataset_version={self.dataset_version!r}, "
            f"git_commit={self.git_commit!r}, "
            f"platform={self.platform!r}"
            f")"
        )

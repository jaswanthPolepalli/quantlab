"""
Tests for quantlab_validation.validation_metadata
"""

from __future__ import annotations

import sys
from datetime import timedelta

import pytest
from pydantic import ValidationError

from quantlab_validation.validation_metadata import ValidationMetadata


class TestValidationMetadataCapture:
    def test_capture_sets_python_version(self) -> None:
        meta = ValidationMetadata.capture(
            dataset_version="v1.0",
            configuration_version="cfg-1.0",
            git_commit="abc1234",
        )
        assert meta.python_version == sys.version

    def test_capture_sets_platform(self) -> None:
        meta = ValidationMetadata.capture(
            dataset_version="v1.0",
            configuration_version="cfg-1.0",
            git_commit="abc1234",
        )
        assert meta.platform == sys.platform

    def test_capture_default_environment(self) -> None:
        meta = ValidationMetadata.capture(
            dataset_version="v1.0",
            configuration_version="cfg-1.0",
            git_commit="abc1234",
        )
        assert meta.execution_environment == "local"

    def test_capture_custom_environment(self) -> None:
        meta = ValidationMetadata.capture(
            dataset_version="v1.0",
            configuration_version="cfg-1.0",
            git_commit="abc1234",
            execution_environment="ci",
        )
        assert meta.execution_environment == "ci"

    def test_capture_with_duration(self) -> None:
        duration = timedelta(seconds=120)
        meta = ValidationMetadata.capture(
            dataset_version="v1.0",
            configuration_version="cfg-1.0",
            git_commit="abc1234",
            duration=duration,
        )
        assert meta.duration == duration

    def test_capture_with_feature_versions(self) -> None:
        meta = ValidationMetadata.capture(
            dataset_version="v1.0",
            configuration_version="cfg-1.0",
            git_commit="abc1234",
            feature_versions={"sma": "v1", "rsi": "v2"},
        )
        assert meta.feature_versions == {"sma": "v1", "rsi": "v2"}

    def test_capture_no_feature_versions(self) -> None:
        meta = ValidationMetadata.capture(
            dataset_version="v1.0",
            configuration_version="cfg-1.0",
            git_commit="abc1234",
        )
        assert meta.feature_versions == {}


class TestValidationMetadataImmutability:
    def test_frozen(self, validation_metadata: ValidationMetadata) -> None:
        with pytest.raises(ValidationError):
            validation_metadata.dataset_version = "v2.0"  # type: ignore[misc]

    def test_with_duration_returns_new_instance(
        self, validation_metadata: ValidationMetadata
    ) -> None:
        new_meta = validation_metadata.with_duration(timedelta(seconds=99))
        assert new_meta.duration == timedelta(seconds=99)
        assert new_meta is not validation_metadata
        # original unchanged
        assert validation_metadata.duration == timedelta(seconds=42)


class TestValidationMetadataValidation:
    def test_empty_dataset_version_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ValidationMetadata(
                dataset_version="",
                configuration_version="cfg-1.0",
                git_commit="abc",
            )

    def test_empty_configuration_version_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ValidationMetadata(
                dataset_version="v1",
                configuration_version="",
                git_commit="abc",
            )

    def test_empty_git_commit_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ValidationMetadata(
                dataset_version="v1",
                configuration_version="cfg",
                git_commit="",
            )

    def test_empty_execution_environment_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ValidationMetadata(
                dataset_version="v1",
                configuration_version="cfg",
                git_commit="abc",
                execution_environment="",
            )


class TestValidationMetadataSerialization:
    def test_to_dict_contains_all_fields(self, validation_metadata: ValidationMetadata) -> None:
        d = validation_metadata.to_dict()
        assert "dataset_version" in d
        assert "configuration_version" in d
        assert "git_commit" in d
        assert "python_version" in d
        assert "platform" in d
        assert "execution_environment" in d

    def test_to_dict_duration_as_seconds(self, validation_metadata: ValidationMetadata) -> None:
        d = validation_metadata.to_dict()
        assert d["duration"] == 42.0

    def test_to_dict_no_duration(self) -> None:
        meta = ValidationMetadata.capture(
            dataset_version="v1.0",
            configuration_version="cfg",
            git_commit="abc",
        )
        d = meta.to_dict()
        assert d["duration"] is None

    def test_repr(self, validation_metadata: ValidationMetadata) -> None:
        r = repr(validation_metadata)
        assert "ValidationMetadata" in r
        assert "v1.0" in r

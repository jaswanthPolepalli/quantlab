"""
Tests for kernel.config.metadata.ConfigurationMetadata
"""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from kernel.config.environment import Environment
from kernel.config.metadata import ConfigurationMetadata


class TestConfigurationMetadata:
    def test_defaults(self) -> None:
        meta = ConfigurationMetadata(environment=Environment.DEVELOPMENT)
        assert meta.config_version == "1.0.0"
        assert meta.sources == []
        assert meta.environment == Environment.DEVELOPMENT
        assert isinstance(meta.loaded_at, datetime)

    def test_loaded_at_is_utc(self) -> None:
        meta = ConfigurationMetadata(environment=Environment.DEVELOPMENT)
        assert meta.loaded_at.tzinfo is not None
        # UTC offset must be zero
        assert meta.loaded_at.utcoffset().total_seconds() == 0  # type: ignore[union-attr]

    def test_sources_recorded(self) -> None:
        meta = ConfigurationMetadata(
            environment=Environment.STAGING,
            sources=[".env", "environment"],
        )
        assert ".env" in meta.sources
        assert "environment" in meta.sources

    def test_immutable(self) -> None:
        meta = ConfigurationMetadata(environment=Environment.DEVELOPMENT)
        with pytest.raises((ValidationError, TypeError)):
            meta.config_version = "2.0.0"  # type: ignore[misc]

    def test_semver_validation_accepts_valid(self) -> None:
        meta = ConfigurationMetadata(
            environment=Environment.DEVELOPMENT,
            config_version="2.3.1",
        )
        assert meta.config_version == "2.3.1"

    def test_semver_validation_rejects_invalid(self) -> None:
        with pytest.raises(ValidationError):
            ConfigurationMetadata(
                environment=Environment.DEVELOPMENT,
                config_version="not-semver",
            )

    def test_environment_field_accepts_all_envs(self) -> None:
        for env in Environment:
            meta = ConfigurationMetadata(environment=env)
            assert meta.environment == env

    def test_loaded_at_can_be_supplied(self) -> None:
        fixed = datetime(2024, 1, 1, tzinfo=UTC)
        meta = ConfigurationMetadata(environment=Environment.TEST, loaded_at=fixed)
        assert meta.loaded_at == fixed

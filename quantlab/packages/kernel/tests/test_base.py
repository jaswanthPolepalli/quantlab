"""
Tests for kernel.config.base.KernelConfig
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from kernel.config.base import KernelConfig
from kernel.config.environment import Environment
from kernel.config.exceptions import InvalidConfigurationException


class TestKernelConfigDefaults:
    def test_default_version(self) -> None:
        cfg = KernelConfig()
        assert cfg.version == "0.1.0"

    def test_default_environment(self) -> None:
        cfg = KernelConfig()
        assert cfg.environment == Environment.DEVELOPMENT

    def test_default_app_name(self) -> None:
        cfg = KernelConfig()
        assert cfg.app_name == "QuantLab"

    def test_default_debug_false(self) -> None:
        cfg = KernelConfig()
        assert cfg.debug is False

    def test_default_timezone_utc(self) -> None:
        cfg = KernelConfig()
        assert cfg.timezone == "UTC"

    def test_default_log_level_info(self) -> None:
        cfg = KernelConfig()
        assert cfg.log_level == "INFO"

    def test_default_metadata_none(self) -> None:
        cfg = KernelConfig()
        assert cfg.metadata is None


class TestKernelConfigImmutability:
    def test_frozen_prevents_field_assignment(self) -> None:
        cfg = KernelConfig()
        with pytest.raises((ValidationError, TypeError)):
            cfg.debug = True  # type: ignore[misc]

    def test_model_copy_produces_new_instance(self) -> None:
        cfg = KernelConfig()
        copy = cfg.model_copy(update={"debug": True})
        assert copy.debug is True
        assert cfg.debug is False


class TestKernelConfigValidation:
    def test_invalid_log_level_raises(self) -> None:
        with pytest.raises(ValidationError, match="log_level"):
            KernelConfig(log_level="VERBOSE")

    def test_log_level_case_insensitive(self) -> None:
        cfg = KernelConfig(log_level="debug")
        assert cfg.log_level == "DEBUG"

    def test_all_valid_log_levels(self) -> None:
        for level in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
            cfg = KernelConfig(log_level=level)
            assert cfg.log_level == level

    def test_invalid_version_raises(self) -> None:
        with pytest.raises(ValidationError, match="version"):
            KernelConfig(version="1.0")

    def test_invalid_version_non_numeric_raises(self) -> None:
        with pytest.raises(ValidationError, match="version"):
            KernelConfig(version="a.b.c")

    def test_valid_version_accepted(self) -> None:
        cfg = KernelConfig(version="1.2.3")
        assert cfg.version == "1.2.3"

    def test_empty_app_name_raises(self) -> None:
        with pytest.raises(ValidationError, match="app_name"):
            KernelConfig(app_name="")

    def test_invalid_timezone_raises(self) -> None:
        with pytest.raises(ValidationError, match="timezone"):
            KernelConfig(timezone="Mars/Olympus")

    def test_valid_timezone_accepted(self) -> None:
        cfg = KernelConfig(timezone="America/New_York")
        assert cfg.timezone == "America/New_York"

    def test_environment_accepts_all_values(self) -> None:
        for env in Environment:
            cfg = KernelConfig(environment=env)
            assert cfg.environment == env


class TestKernelConfigToDict:
    def test_to_dict_returns_dict(self) -> None:
        cfg = KernelConfig()
        result = cfg.to_dict()
        assert isinstance(result, dict)

    def test_to_dict_contains_expected_keys(self) -> None:
        cfg = KernelConfig()
        result = cfg.to_dict()
        for key in ("version", "environment", "app_name", "debug", "timezone", "log_level"):
            assert key in result

    def test_to_dict_environment_is_string(self) -> None:
        cfg = KernelConfig()
        result = cfg.to_dict()
        assert isinstance(result["environment"], str)
        assert result["environment"] == "development"

    def test_to_dict_metadata_none_when_not_set(self) -> None:
        cfg = KernelConfig()
        assert cfg.to_dict()["metadata"] is None

    def test_export_equals_to_dict(self) -> None:
        cfg = KernelConfig()
        assert cfg.export() == cfg.to_dict()

    def test_to_dict_metadata_serialised_when_present(self) -> None:
        from kernel.config.metadata import ConfigurationMetadata

        meta = ConfigurationMetadata(environment=Environment.DEVELOPMENT)
        cfg = KernelConfig(metadata=meta)
        result = cfg.to_dict()
        assert isinstance(result["metadata"], dict)
        assert "loaded_at" in result["metadata"]  # type: ignore[operator]
        assert "sources" in result["metadata"]  # type: ignore[operator]


class TestKernelConfigRaiseInvalid:
    def test_raise_invalid_raises_correct_exception(self) -> None:
        with pytest.raises(InvalidConfigurationException) as exc_info:
            KernelConfig._raise_invalid("myfield", "bad value")
        assert exc_info.value.key == "myfield"
        assert exc_info.value.reason == "bad value"

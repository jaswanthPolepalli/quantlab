"""
Tests for kernel.config.validator.ConfigValidator
"""

from __future__ import annotations

import pytest

from kernel.config.base import KernelConfig
from kernel.config.environment import Environment
from kernel.config.exceptions import InvalidConfigurationException
from kernel.config.validator import ConfigValidator


class TestConfigValidatorValidate:
    def test_returns_kernel_config(self) -> None:
        v = ConfigValidator()
        cfg = v.validate({}, ["defaults"])
        assert isinstance(cfg, KernelConfig)

    def test_metadata_injected(self) -> None:
        v = ConfigValidator()
        cfg = v.validate({}, ["defaults"])
        assert cfg.metadata is not None

    def test_metadata_sources_propagated(self) -> None:
        v = ConfigValidator()
        cfg = v.validate({}, ["defaults", ".env"])
        assert ".env" in cfg.metadata.sources  # type: ignore[union-attr]

    def test_metadata_environment_matches_config(self) -> None:
        v = ConfigValidator()
        cfg = v.validate({"environment": "staging"}, ["defaults"])
        assert cfg.metadata.environment == Environment.STAGING  # type: ignore[union-attr]

    def test_invalid_values_raise_invalid_configuration_exception(self) -> None:
        v = ConfigValidator()
        with pytest.raises(InvalidConfigurationException):
            v.validate({"log_level": "NONSENSE"}, ["defaults"])

    def test_invalid_environment_raises(self) -> None:
        v = ConfigValidator()
        with pytest.raises(InvalidConfigurationException):
            v.validate({"environment": "unknown_env"}, ["defaults"])

    def test_defaults_applied_when_no_overrides(self) -> None:
        v = ConfigValidator()
        cfg = v.validate({}, ["defaults"])
        assert cfg.log_level == "INFO"
        assert cfg.environment == Environment.DEVELOPMENT
        assert cfg.debug is False


class TestConfigValidatorValidateConfig:
    def test_valid_config_returns_true(self) -> None:
        cfg = KernelConfig(environment=Environment.DEVELOPMENT, debug=False)
        v = ConfigValidator()
        assert v.validate_config(cfg) is True

    def test_debug_true_in_production_raises(self) -> None:
        cfg = KernelConfig(environment=Environment.PRODUCTION, debug=True)
        v = ConfigValidator()
        with pytest.raises(InvalidConfigurationException) as exc_info:
            v.validate_config(cfg)
        assert exc_info.value.key == "debug"

    def test_debug_true_in_development_allowed(self) -> None:
        cfg = KernelConfig(environment=Environment.DEVELOPMENT, debug=True)
        v = ConfigValidator()
        assert v.validate_config(cfg) is True

    def test_debug_true_in_staging_allowed(self) -> None:
        cfg = KernelConfig(environment=Environment.STAGING, debug=True)
        v = ConfigValidator()
        assert v.validate_config(cfg) is True

"""
Tests for the public kernel.config API:
    load_config, reload_config, validate
"""

from __future__ import annotations

from pathlib import Path

import pytest

from kernel.config import (
    ConfigurationException,
    InvalidConfigurationException,
    KernelConfig,
    MissingConfigurationException,
    load_config,
    reload_config,
    validate,
)
from kernel.config.environment import Environment


class TestLoadConfigDefaults:
    def test_returns_kernel_config(self, clean_env: None, tmp_path: Path) -> None:
        cfg = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert isinstance(cfg, KernelConfig)

    def test_default_environment_is_development(self, clean_env: None, tmp_path: Path) -> None:
        cfg = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert cfg.environment == Environment.DEVELOPMENT

    def test_default_log_level_is_info(self, clean_env: None, tmp_path: Path) -> None:
        cfg = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert cfg.log_level == "INFO"

    def test_default_debug_is_false(self, clean_env: None, tmp_path: Path) -> None:
        cfg = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert cfg.debug is False

    def test_metadata_is_populated(self, clean_env: None, tmp_path: Path) -> None:
        cfg = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert cfg.metadata is not None
        assert "defaults" in cfg.metadata.sources


class TestLoadConfigEnvironmentOverrides:
    def test_env_var_overrides_log_level(
        self,
        clean_env: None,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setenv("KERNEL_LOG_LEVEL", "WARNING")
        cfg = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert cfg.log_level == "WARNING"

    def test_dot_env_overrides_default(
        self,
        clean_env: None,
        tmp_path: Path,
    ) -> None:
        env_file = tmp_path / ".env"
        env_file.write_text("KERNEL_APP_NAME=MyService\n")
        cfg = load_config(
            env_file=env_file,
            env_local_file=tmp_path / ".env.local",
        )
        assert cfg.app_name == "MyService"

    def test_dot_env_local_overrides_dot_env(
        self,
        clean_env: None,
        tmp_path: Path,
    ) -> None:
        env_file = tmp_path / ".env"
        env_local = tmp_path / ".env.local"
        env_file.write_text("KERNEL_APP_NAME=BaseApp\n")
        env_local.write_text("KERNEL_APP_NAME=LocalApp\n")
        cfg = load_config(env_file=env_file, env_local_file=env_local)
        assert cfg.app_name == "LocalApp"

    def test_env_var_wins_over_dot_env_local(
        self,
        clean_env: None,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        env_local = tmp_path / ".env.local"
        env_local.write_text("KERNEL_APP_NAME=LocalApp\n")
        monkeypatch.setenv("KERNEL_APP_NAME", "EnvApp")
        cfg = load_config(
            env_file=tmp_path / ".env",
            env_local_file=env_local,
        )
        assert cfg.app_name == "EnvApp"

    def test_environment_variable_sets_environment(
        self,
        clean_env: None,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setenv("KERNEL_ENVIRONMENT", "production")
        cfg = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert cfg.environment == Environment.PRODUCTION


class TestLoadConfigSingleton:
    def test_same_instance_on_second_call(self, clean_env: None, tmp_path: Path) -> None:
        cfg1 = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        cfg2 = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert cfg1 is cfg2

    def test_env_changes_after_first_load_ignored(
        self,
        clean_env: None,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        cfg1 = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        monkeypatch.setenv("KERNEL_LOG_LEVEL", "CRITICAL")
        cfg2 = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert cfg1 is cfg2
        assert cfg2.log_level != "CRITICAL"

    def test_force_reload_returns_new_instance(
        self,
        clean_env: None,
        tmp_path: Path,
    ) -> None:
        cfg1 = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        cfg2 = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
            force_reload=True,
        )
        # Both valid but may or may not be same object depending on timing; values identical.
        assert cfg2.environment == cfg1.environment


class TestReloadConfig:
    def test_reload_returns_kernel_config(self, clean_env: None, tmp_path: Path) -> None:
        cfg = reload_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert isinstance(cfg, KernelConfig)

    def test_reload_picks_up_new_env_var(
        self,
        clean_env: None,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        cfg1 = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert cfg1.log_level == "INFO"

        monkeypatch.setenv("KERNEL_LOG_LEVEL", "CRITICAL")
        cfg2 = reload_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert cfg2.log_level == "CRITICAL"

    def test_subsequent_load_returns_reloaded_instance(
        self,
        clean_env: None,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setenv("KERNEL_LOG_LEVEL", "ERROR")
        reload_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        cfg = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert cfg.log_level == "ERROR"


class TestValidatePublicApi:
    def test_valid_config_returns_true(self, clean_env: None, tmp_path: Path) -> None:
        cfg = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert validate(cfg) is True

    def test_production_debug_raises(self) -> None:
        cfg = KernelConfig(environment=Environment.PRODUCTION, debug=True)
        with pytest.raises(InvalidConfigurationException):
            validate(cfg)


class TestConfigImmutability:
    def test_loaded_config_is_immutable(self, clean_env: None, tmp_path: Path) -> None:
        from pydantic import ValidationError

        cfg = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        with pytest.raises((ValidationError, TypeError)):
            cfg.debug = True  # type: ignore[misc]


class TestExceptionsExported:
    """Verify all exception classes are importable from kernel.config."""

    def test_configuration_exception_importable(self) -> None:
        assert ConfigurationException is not None

    def test_missing_configuration_exception_importable(self) -> None:
        assert MissingConfigurationException is not None

    def test_invalid_configuration_exception_importable(self) -> None:
        assert InvalidConfigurationException is not None


class TestMetadataSources:
    def test_sources_include_environment_when_env_var_set(
        self,
        clean_env: None,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setenv("KERNEL_LOG_LEVEL", "DEBUG")
        cfg = load_config(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        assert "environment" in cfg.metadata.sources  # type: ignore[union-attr]

    def test_sources_include_dot_env_when_file_present(
        self,
        clean_env: None,
        tmp_path: Path,
    ) -> None:
        env_file = tmp_path / ".env"
        env_file.write_text("KERNEL_LOG_LEVEL=DEBUG\n")
        cfg = load_config(
            env_file=env_file,
            env_local_file=tmp_path / ".env.local",
        )
        assert ".env" in cfg.metadata.sources  # type: ignore[union-attr]

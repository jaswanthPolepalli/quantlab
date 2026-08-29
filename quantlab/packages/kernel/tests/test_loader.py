"""
Tests for kernel.config.loader.ConfigLoader
"""

from __future__ import annotations

from pathlib import Path

import pytest

from kernel.config.environment import Environment
from kernel.config.exceptions import MissingConfigurationException
from kernel.config.loader import ConfigLoader, _coerce


class TestConfigLoaderDefaults:
    """No .env files present, no environment variables set."""

    def test_load_returns_tuple(self, tmp_path: Path, clean_env: None) -> None:
        loader = ConfigLoader(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        values, sources = loader.load()
        assert isinstance(values, dict)
        assert isinstance(sources, list)

    def test_sources_contains_defaults(self, tmp_path: Path, clean_env: None) -> None:
        loader = ConfigLoader(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        _, sources = loader.load()
        assert "defaults" in sources

    def test_no_env_files_yields_only_defaults(self, tmp_path: Path, clean_env: None) -> None:
        loader = ConfigLoader(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        values, sources = loader.load()
        assert sources == ["defaults"]
        assert values == {}


class TestConfigLoaderDotEnv:
    def test_reads_dot_env(
        self,
        tmp_env_file: Path,
        tmp_env_local_file: Path,
        clean_env: None,
    ) -> None:
        tmp_env_file.write_text("KERNEL_LOG_LEVEL=DEBUG\n")
        loader = ConfigLoader(env_file=tmp_env_file, env_local_file=tmp_env_local_file)
        values, sources = loader.load()
        assert values.get("log_level") == "DEBUG"
        assert ".env" in sources

    def test_reads_dot_env_local(
        self,
        tmp_env_file: Path,
        tmp_env_local_file: Path,
        clean_env: None,
    ) -> None:
        tmp_env_file.write_text("KERNEL_LOG_LEVEL=INFO\n")
        tmp_env_local_file.write_text("KERNEL_LOG_LEVEL=WARNING\n")
        loader = ConfigLoader(env_file=tmp_env_file, env_local_file=tmp_env_local_file)
        values, sources = loader.load()
        # .env.local should win
        assert values.get("log_level") == "WARNING"
        assert ".env.local" in sources

    def test_env_local_overrides_env(
        self,
        tmp_env_file: Path,
        tmp_env_local_file: Path,
        clean_env: None,
    ) -> None:
        tmp_env_file.write_text("KERNEL_APP_NAME=BaseApp\n")
        tmp_env_local_file.write_text("KERNEL_APP_NAME=LocalApp\n")
        loader = ConfigLoader(env_file=tmp_env_file, env_local_file=tmp_env_local_file)
        values, _ = loader.load()
        assert values["app_name"] == "LocalApp"

    def test_missing_dot_env_ignored(self, tmp_path: Path, clean_env: None) -> None:
        loader = ConfigLoader(
            env_file=tmp_path / "nonexistent.env",
            env_local_file=tmp_path / "nonexistent.local",
        )
        _values, sources = loader.load()
        assert ".env" not in sources
        assert ".env.local" not in sources


class TestConfigLoaderEnvironmentVariables:
    def test_env_var_overrides_dot_env(
        self,
        tmp_env_file: Path,
        tmp_env_local_file: Path,
        monkeypatch: pytest.MonkeyPatch,
        clean_env: None,
    ) -> None:
        tmp_env_file.write_text("KERNEL_LOG_LEVEL=INFO\n")
        monkeypatch.setenv("KERNEL_LOG_LEVEL", "ERROR")
        loader = ConfigLoader(env_file=tmp_env_file, env_local_file=tmp_env_local_file)
        values, sources = loader.load()
        assert values["log_level"] == "ERROR"
        assert "environment" in sources

    def test_quantlab_prefix_variables_accepted(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        clean_env: None,
    ) -> None:
        monkeypatch.setenv("QUANTLAB_ENVIRONMENT", "staging")
        loader = ConfigLoader(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        values, _ = loader.load()
        assert values.get("environment") == "staging"

    def test_debug_env_var_coerced_true(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        clean_env: None,
    ) -> None:
        monkeypatch.setenv("KERNEL_DEBUG", "true")
        loader = ConfigLoader(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        values, _ = loader.load()
        assert values["debug"] is True

    def test_debug_env_var_coerced_false(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        clean_env: None,
    ) -> None:
        monkeypatch.setenv("KERNEL_DEBUG", "false")
        loader = ConfigLoader(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        values, _ = loader.load()
        assert values["debug"] is False

    def test_debug_env_var_coerced_yes(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        clean_env: None,
    ) -> None:
        monkeypatch.setenv("KERNEL_DEBUG", "yes")
        loader = ConfigLoader(
            env_file=tmp_path / ".env",
            env_local_file=tmp_path / ".env.local",
        )
        values, _ = loader.load()
        assert values["debug"] is True


class TestConfigLoaderBuildMetadata:
    def test_build_metadata_returns_metadata(self) -> None:
        from kernel.config.metadata import ConfigurationMetadata

        meta = ConfigLoader.build_metadata(
            sources=["defaults", ".env"],
            environment=Environment.DEVELOPMENT,
        )
        assert isinstance(meta, ConfigurationMetadata)
        assert meta.environment == Environment.DEVELOPMENT
        assert ".env" in meta.sources

    def test_build_metadata_environment_set(self) -> None:
        meta = ConfigLoader.build_metadata(
            sources=["defaults"],
            environment=Environment.PRODUCTION,
        )
        assert meta.environment == Environment.PRODUCTION


class TestConfigLoaderAssertRequired:
    def test_passes_when_key_present(self) -> None:
        ConfigLoader.assert_required({"log_level": "INFO"}, ["log_level"])

    def test_raises_when_key_missing(self) -> None:
        with pytest.raises(MissingConfigurationException) as exc_info:
            ConfigLoader.assert_required({}, ["app_name"])
        assert exc_info.value.key == "app_name"


class TestCoerce:
    def test_debug_true_variants(self) -> None:
        for v in ("true", "True", "TRUE", "1", "yes", "Yes", "YES"):
            assert _coerce("debug", v) is True

    def test_debug_false_variants(self) -> None:
        for v in ("false", "False", "FALSE", "0", "no", "No"):
            assert _coerce("debug", v) is False

    def test_non_debug_field_passthrough(self) -> None:
        assert _coerce("log_level", "DEBUG") == "DEBUG"
        assert _coerce("app_name", "MyApp") == "MyApp"

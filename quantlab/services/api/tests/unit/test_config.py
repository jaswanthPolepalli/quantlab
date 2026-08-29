"""Unit tests for application configuration."""

from __future__ import annotations

import pytest

from quantlab_api.core.config import Environment, LogLevel, Settings


@pytest.mark.unit
class TestSettings:
    """Tests for Settings model."""

    def test_default_environment(self) -> None:
        settings = Settings()
        assert settings.environment == Environment.DEVELOPMENT

    def test_default_port(self) -> None:
        settings = Settings()
        assert settings.port == 8000

    def test_default_log_level(self) -> None:
        settings = Settings()
        assert settings.log_level == LogLevel.INFO

    def test_is_development_true(self) -> None:
        settings = Settings(environment="development")
        assert settings.is_development is True

    def test_is_development_false(self) -> None:
        settings = Settings(environment="production")
        assert settings.is_development is False

    def test_is_production_true(self) -> None:
        settings = Settings(environment="production")
        assert settings.is_production is True

    def test_cors_origins_default(self) -> None:
        settings = Settings()
        assert "http://localhost:3000" in settings.cors_origins

    def test_cors_origins_from_comma_separated_string(self) -> None:
        settings = Settings(cors_origins="http://localhost:3000,http://localhost:4000")  # type: ignore[arg-type]
        assert len(settings.cors_origins) == 2
        assert "http://localhost:3000" in settings.cors_origins
        assert "http://localhost:4000" in settings.cors_origins

    def test_api_prefix(self) -> None:
        settings = Settings()
        assert settings.api_prefix == "/api/v1"

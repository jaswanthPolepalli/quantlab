"""
Tests for kernel.config.environment.Environment
"""

import pytest

from kernel.config.environment import Environment


class TestEnvironment:
    def test_all_values_are_strings(self) -> None:
        for member in Environment:
            assert isinstance(member.value, str)

    def test_development(self) -> None:
        assert Environment.DEVELOPMENT.value == "development"

    def test_staging(self) -> None:
        assert Environment.STAGING.value == "staging"

    def test_production(self) -> None:
        assert Environment.PRODUCTION.value == "production"

    def test_test(self) -> None:
        assert Environment.TEST.value == "test"

    def test_str_enum_identity(self) -> None:
        assert Environment.DEVELOPMENT == "development"

    def test_lookup_by_value(self) -> None:
        assert Environment("development") == Environment.DEVELOPMENT
        assert Environment("production") == Environment.PRODUCTION

    def test_missing_value_returns_none(self) -> None:
        result = Environment._missing_("unknown_env")
        assert result is None

    def test_invalid_value_raises_value_error(self) -> None:
        with pytest.raises(ValueError):
            Environment("invalid_env_name")

    def test_four_members(self) -> None:
        assert len(Environment) == 4

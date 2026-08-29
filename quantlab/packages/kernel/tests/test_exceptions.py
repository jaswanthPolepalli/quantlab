"""
Tests for kernel.config.exceptions
"""

import pytest

from kernel.config.exceptions import (
    ConfigurationException,
    InvalidConfigurationException,
    MissingConfigurationException,
)


class TestConfigurationException:
    def test_is_exception_subclass(self) -> None:
        exc = ConfigurationException("boom")
        assert isinstance(exc, Exception)

    def test_message_stored(self) -> None:
        exc = ConfigurationException("boom")
        assert exc.message == "boom"

    def test_str_representation(self) -> None:
        exc = ConfigurationException("boom")
        assert "boom" in str(exc)

    def test_repr(self) -> None:
        exc = ConfigurationException("boom")
        assert "ConfigurationException" in repr(exc)
        assert "boom" in repr(exc)

    def test_can_be_raised_and_caught(self) -> None:
        with pytest.raises(ConfigurationException, match="boom"):
            raise ConfigurationException("boom")


class TestMissingConfigurationException:
    def test_is_configuration_exception_subclass(self) -> None:
        exc = MissingConfigurationException("MY_KEY")
        assert isinstance(exc, ConfigurationException)

    def test_key_stored(self) -> None:
        exc = MissingConfigurationException("MY_KEY")
        assert exc.key == "MY_KEY"

    def test_message_contains_key(self) -> None:
        exc = MissingConfigurationException("MY_KEY")
        assert "MY_KEY" in exc.message

    def test_can_be_raised_and_caught_as_base(self) -> None:
        with pytest.raises(ConfigurationException):
            raise MissingConfigurationException("X")

    def test_can_be_raised_and_caught_specifically(self) -> None:
        with pytest.raises(MissingConfigurationException):
            raise MissingConfigurationException("X")


class TestInvalidConfigurationException:
    def test_is_configuration_exception_subclass(self) -> None:
        exc = InvalidConfigurationException("log_level", "bad value")
        assert isinstance(exc, ConfigurationException)

    def test_key_and_reason_stored(self) -> None:
        exc = InvalidConfigurationException("log_level", "bad value")
        assert exc.key == "log_level"
        assert exc.reason == "bad value"

    def test_message_contains_key_and_reason(self) -> None:
        exc = InvalidConfigurationException("log_level", "bad value")
        assert "log_level" in exc.message
        assert "bad value" in exc.message

    def test_can_be_raised_and_caught_as_base(self) -> None:
        with pytest.raises(ConfigurationException):
            raise InvalidConfigurationException("k", "r")

    def test_can_be_raised_and_caught_specifically(self) -> None:
        with pytest.raises(InvalidConfigurationException):
            raise InvalidConfigurationException("k", "r")

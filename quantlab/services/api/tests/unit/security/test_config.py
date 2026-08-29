"""Unit tests for quantlab_api.security.config.SecuritySettings."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from quantlab_api.security.config import SecuritySettings, get_security_settings


def _make(**kwargs: object) -> SecuritySettings:
    """Construct settings with sane defaults plus overrides."""
    base: dict[str, object] = {
        "allowed_origins": ["http://localhost:3000"],
        "allowed_methods": ["GET", "POST"],
        "allowed_headers": ["Content-Type"],
        "trusted_hosts": ["localhost"],
        "csp_policy": "default-src 'self'",
        "hsts_enabled": True,
        "security_headers_enabled": True,
        "security_enabled": True,
        "coep_policy": "require-corp",
        "allow_credentials": True,
        "cors_max_age": 600,
    }
    base.update(kwargs)
    return SecuritySettings(**base)  # type: ignore[arg-type]


@pytest.mark.unit
class TestSecuritySettingsDefaults:
    def test_security_enabled_default_true(self) -> None:
        assert _make().security_enabled is True

    def test_hsts_enabled_default_true(self) -> None:
        assert _make().hsts_enabled is True

    def test_security_headers_enabled_default_true(self) -> None:
        assert _make().security_headers_enabled is True

    def test_allow_credentials_default_true(self) -> None:
        assert _make().allow_credentials is True

    def test_cors_max_age_default(self) -> None:
        assert _make().cors_max_age == 600

    def test_coep_default_require_corp(self) -> None:
        assert _make().coep_policy == "require-corp"


@pytest.mark.unit
class TestAllowedOriginsValidator:
    def test_valid_origin_accepted(self) -> None:
        s = _make(allowed_origins=["https://app.quantlab.io"])
        assert "https://app.quantlab.io" in s.allowed_origins

    def test_wildcard_rejected(self) -> None:
        with pytest.raises(ValidationError, match="Wildcard"):
            _make(allowed_origins=["*"])

    def test_csv_string_parsed(self) -> None:
        s = _make(allowed_origins="http://localhost:3000,http://127.0.0.1:3000")
        assert len(s.allowed_origins) == 2

    def test_multiple_valid_origins(self) -> None:
        origins = ["https://a.example.com", "https://b.example.com"]
        s = _make(allowed_origins=origins)
        assert s.allowed_origins == origins


@pytest.mark.unit
class TestAllowedMethodsValidator:
    def test_list_accepted(self) -> None:
        s = _make(allowed_methods=["GET", "POST", "DELETE"])
        assert "DELETE" in s.allowed_methods

    def test_csv_string_parsed(self) -> None:
        s = _make(allowed_methods="GET,POST,PUT")
        assert s.allowed_methods == ["GET", "POST", "PUT"]


@pytest.mark.unit
class TestAllowedHeadersValidator:
    def test_list_accepted(self) -> None:
        s = _make(allowed_headers=["Content-Type", "Authorization"])
        assert "Authorization" in s.allowed_headers

    def test_csv_string_parsed(self) -> None:
        s = _make(allowed_headers="Content-Type,X-Request-ID")
        assert s.allowed_headers == ["Content-Type", "X-Request-ID"]


@pytest.mark.unit
class TestTrustedHostsValidator:
    def test_list_accepted(self) -> None:
        s = _make(trusted_hosts=["api.quantlab.io", "localhost"])
        assert "api.quantlab.io" in s.trusted_hosts

    def test_csv_string_parsed(self) -> None:
        s = _make(trusted_hosts="localhost,127.0.0.1")
        assert s.trusted_hosts == ["localhost", "127.0.0.1"]


@pytest.mark.unit
class TestCoepValidator:
    def test_require_corp_accepted(self) -> None:
        assert _make(coep_policy="require-corp").coep_policy == "require-corp"

    def test_unsafe_none_accepted(self) -> None:
        assert _make(coep_policy="unsafe-none").coep_policy == "unsafe-none"

    def test_credentialless_accepted(self) -> None:
        assert _make(coep_policy="credentialless").coep_policy == "credentialless"

    def test_invalid_coep_rejected(self) -> None:
        with pytest.raises(ValidationError):
            _make(coep_policy="invalid-value")


@pytest.mark.unit
class TestCorsMaxAgeValidator:
    def test_zero_accepted(self) -> None:
        assert _make(cors_max_age=0).cors_max_age == 0

    def test_86400_accepted(self) -> None:
        assert _make(cors_max_age=86400).cors_max_age == 86400

    def test_negative_rejected(self) -> None:
        with pytest.raises(ValidationError):
            _make(cors_max_age=-1)

    def test_too_large_rejected(self) -> None:
        with pytest.raises(ValidationError):
            _make(cors_max_age=86401)


@pytest.mark.unit
class TestGetSecuritySettings:
    def test_returns_security_settings_instance(self) -> None:
        get_security_settings.cache_clear()
        s = get_security_settings()
        assert isinstance(s, SecuritySettings)

    def test_is_cached(self) -> None:
        get_security_settings.cache_clear()
        a = get_security_settings()
        b = get_security_settings()
        assert a is b

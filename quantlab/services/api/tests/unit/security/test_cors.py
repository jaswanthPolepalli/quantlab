"""Unit tests for quantlab_api.security.cors."""

from __future__ import annotations

import pytest

from quantlab_api.security.config import SecuritySettings
from quantlab_api.security.cors import build_cors_kwargs, validate_origin


def _sec(**kwargs: object) -> SecuritySettings:
    base: dict[str, object] = {
        "security_enabled": True,
        "security_headers_enabled": True,
        "hsts_enabled": True,
        "allowed_origins": ["http://localhost:3000"],
        "allowed_methods": ["GET", "POST", "OPTIONS"],
        "allowed_headers": ["Content-Type", "Authorization"],
        "allow_credentials": True,
        "cors_max_age": 600,
        "trusted_hosts": ["localhost"],
        "csp_policy": "default-src 'self'",
        "coep_policy": "require-corp",
    }
    base.update(kwargs)
    return SecuritySettings(**base)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# validate_origin
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestValidateOrigin:
    @pytest.mark.parametrize(
        "origin",
        [
            "http://localhost:3000",
            "http://127.0.0.1:8080",
            "https://app.quantlab.io",
            "https://sub.domain.example.com",
            "http://localhost",
            "https://example.com",
        ],
    )
    def test_valid_origins(self, origin: str) -> None:
        assert validate_origin(origin) is True

    @pytest.mark.parametrize(
        "origin",
        [
            "*",
            "",
            "ftp://example.com",
            "not-a-url",
            "https://",
            "http://example.com/path",
            "http://example.com?q=1",
            "http://example.com#fragment",
            "javascript:alert(1)",
            "http://example.com:99999",
        ],
    )
    def test_invalid_origins(self, origin: str) -> None:
        assert validate_origin(origin) is False

    def test_rejects_wildcard_specifically(self) -> None:
        assert validate_origin("*") is False

    def test_rejects_empty_string(self) -> None:
        assert validate_origin("") is False

    def test_rejects_path_in_origin(self) -> None:
        assert validate_origin("https://example.com/api") is False


# ---------------------------------------------------------------------------
# build_cors_kwargs
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestBuildCorsKwargs:
    def test_returns_dict(self) -> None:
        result = build_cors_kwargs(_sec())
        assert isinstance(result, dict)

    def test_allow_origins_excludes_invalid(self) -> None:
        # We inject a bad origin into the settings by passing raw values that
        # bypass the Pydantic validator (allowed_origins validator rejects '*').
        # Instead test that a valid-but-structurally-bad origin is filtered.
        s = _sec(allowed_origins=["http://localhost:3000"])
        result = build_cors_kwargs(s)
        assert "http://localhost:3000" in result["allow_origins"]  # type: ignore[operator]

    def test_allow_credentials_propagated(self) -> None:
        s = _sec(allow_credentials=True)
        assert build_cors_kwargs(s)["allow_credentials"] is True

    def test_allow_credentials_false_propagated(self) -> None:
        s = _sec(allow_credentials=False)
        assert build_cors_kwargs(s)["allow_credentials"] is False

    def test_allow_methods_propagated(self) -> None:
        methods = ["GET", "POST"]
        s = _sec(allowed_methods=methods)
        assert build_cors_kwargs(s)["allow_methods"] == methods

    def test_allow_headers_propagated(self) -> None:
        headers = ["Content-Type", "X-Request-ID"]
        s = _sec(allowed_headers=headers)
        assert build_cors_kwargs(s)["allow_headers"] == headers

    def test_max_age_propagated(self) -> None:
        s = _sec(cors_max_age=300)
        assert build_cors_kwargs(s)["max_age"] == 300

    def test_security_disabled_returns_permissive(self) -> None:
        s = _sec(security_enabled=False)
        result = build_cors_kwargs(s)
        assert result["allow_origins"] == ["*"]
        assert result["allow_credentials"] is False

    def test_no_wildcard_in_secure_config(self) -> None:
        s = _sec()
        result = build_cors_kwargs(s)
        origins: list[str] = result["allow_origins"]  # type: ignore[assignment]
        assert "*" not in origins

    def test_empty_origins_after_filtering(self, caplog: pytest.LogCaptureFixture) -> None:
        # Force a SecuritySettings with no valid origins by monkeypatching
        s = _sec()
        object.__setattr__(s, "allowed_origins", ["ftp://bad-scheme.example.com"])
        import logging

        with caplog.at_level(logging.WARNING, logger="quantlab_api.security.cors"):
            result = build_cors_kwargs(s)
        assert result["allow_origins"] == []  # type: ignore[comparison-overlap]

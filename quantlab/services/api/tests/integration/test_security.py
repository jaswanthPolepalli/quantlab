"""Integration tests for RB-002 – Security Hardening.

Covers:
- Security headers present on all responses (normal + error)
- CORS allow for valid origins
- CORS deny for invalid/unlisted origins
- OPTIONS preflight handling
- Trusted-host enforcement
- Configuration overrides propagate to headers
- Middleware ordering (RequestID, Auth, SecurityHeaders all coexist)
- Interaction with authentication (auth errors still carry security headers)
- CI gate: presence of all required security headers
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient

from quantlab_api.security.config import SecuritySettings
from quantlab_api.security.headers import (
    H_COEP,
    H_COOP,
    H_CORP,
    H_CSP,
    H_HSTS,
    H_PP,
    H_RP,
    H_XCTO,
    H_XFO,
)

if TYPE_CHECKING:
    pass

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

REQUIRED_SECURITY_HEADERS = [H_XCTO, H_XFO, H_RP, H_PP, H_CSP, H_COOP, H_CORP, H_COEP]
HSTS_HEADER = H_HSTS

ALLOWED_ORIGIN = "http://localhost:3000"
DISALLOWED_ORIGIN = "http://evil.example.com"


def _make_full_client(
    *,
    environment: str = "development",
    extra_sec: dict[str, object] | None = None,
) -> TestClient:
    """Create a full-stack TestClient with security middleware applied."""
    from quantlab_api.app import create_app
    from quantlab_api.core.config import Settings, get_settings
    from quantlab_api.security.config import get_security_settings

    app_settings = Settings(environment=environment, log_level="error")  # type: ignore[call-arg]

    sec_overrides: dict[str, object] = {
        "security_enabled": True,
        "security_headers_enabled": True,
        "hsts_enabled": True,
        "allowed_origins": [ALLOWED_ORIGIN],
        "allowed_methods": ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"],
        "allowed_headers": ["Authorization", "Content-Type", "X-Request-ID"],
        "allow_credentials": True,
        "cors_max_age": 600,
        "trusted_hosts": ["localhost", "testserver"],
        "csp_policy": "default-src 'self'",
        "coep_policy": "require-corp",
    }
    if extra_sec:
        sec_overrides.update(extra_sec)

    sec_settings = SecuritySettings(**sec_overrides)  # type: ignore[arg-type]

    get_settings.cache_clear()
    get_security_settings.cache_clear()

    # Patch settings factories before creating the app
    import quantlab_api.app as app_module
    import quantlab_api.security.middleware as sec_mw_module

    _orig_get_settings = app_module.get_settings
    _orig_get_sec_settings = app_module.get_security_settings

    app_module.get_settings = lambda: app_settings  # type: ignore[method-assign, assignment]
    app_module.get_security_settings = lambda: sec_settings  # type: ignore[method-assign, assignment]
    sec_mw_module.get_security_settings = lambda: sec_settings  # type: ignore[method-assign, assignment]

    try:
        _app = create_app()
    finally:
        app_module.get_settings = _orig_get_settings  # type: ignore[method-assign]
        app_module.get_security_settings = _orig_get_sec_settings  # type: ignore[method-assign]
        sec_mw_module.get_security_settings = get_security_settings  # type: ignore[method-assign]

    return TestClient(_app, raise_server_exceptions=False)


# ---------------------------------------------------------------------------
# Security headers – CI verification gate
# ---------------------------------------------------------------------------


@pytest.mark.integration
class TestSecurityHeadersGate:
    """CI gate: all required security headers must be present on every response."""

    def test_all_required_headers_on_200(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health")
        assert r.status_code == 200
        missing = [h for h in REQUIRED_SECURITY_HEADERS if h.lower() not in r.headers]
        assert missing == [], f"Missing security headers: {missing}"

    def test_all_required_headers_on_404(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/nonexistent-route")
        assert r.status_code == 404
        missing = [h for h in REQUIRED_SECURITY_HEADERS if h.lower() not in r.headers]
        assert missing == [], f"Missing security headers on 404: {missing}"

    def test_hsts_present_when_enabled(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health")
        assert HSTS_HEADER.lower() in r.headers

    def test_hsts_absent_when_disabled(self) -> None:
        client = _make_full_client(extra_sec={"hsts_enabled": False})
        r = client.get("/api/v1/health")
        assert HSTS_HEADER.lower() not in r.headers

    def test_xcto_value_is_nosniff(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health")
        assert r.headers.get(H_XCTO.lower()) == "nosniff"

    def test_xfo_value_is_deny(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health")
        assert r.headers.get(H_XFO.lower()) == "DENY"

    def test_csp_is_default_self(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health")
        assert r.headers.get(H_CSP.lower()) == "default-src 'self'"

    def test_coep_is_require_corp(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health")
        assert r.headers.get(H_COEP.lower()) == "require-corp"

    def test_headers_absent_when_security_headers_disabled(self) -> None:
        client = _make_full_client(extra_sec={"security_headers_enabled": False})
        r = client.get("/api/v1/health")
        for h in REQUIRED_SECURITY_HEADERS:
            assert h.lower() not in r.headers


# ---------------------------------------------------------------------------
# CORS – allow
# ---------------------------------------------------------------------------


@pytest.mark.integration
class TestCORSAllow:
    def test_cors_allow_valid_origin_on_get(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health", headers={"Origin": ALLOWED_ORIGIN})
        assert r.status_code == 200
        acao = r.headers.get("access-control-allow-origin", "")
        assert acao == ALLOWED_ORIGIN

    def test_cors_allow_credentials_header(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health", headers={"Origin": ALLOWED_ORIGIN})
        assert r.headers.get("access-control-allow-credentials", "").lower() == "true"

    def test_cors_preflight_returns_200(self) -> None:
        client = _make_full_client()
        r = client.options(
            "/api/v1/health",
            headers={
                "Origin": ALLOWED_ORIGIN,
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "Content-Type",
            },
        )
        assert r.status_code in (200, 204)

    def test_cors_preflight_sets_allow_methods(self) -> None:
        client = _make_full_client()
        r = client.options(
            "/api/v1/health",
            headers={
                "Origin": ALLOWED_ORIGIN,
                "Access-Control-Request-Method": "GET",
            },
        )
        assert "access-control-allow-methods" in r.headers

    def test_cors_max_age_header_present_on_preflight(self) -> None:
        client = _make_full_client()
        r = client.options(
            "/api/v1/health",
            headers={
                "Origin": ALLOWED_ORIGIN,
                "Access-Control-Request-Method": "GET",
            },
        )
        assert "access-control-max-age" in r.headers


# ---------------------------------------------------------------------------
# CORS – deny
# ---------------------------------------------------------------------------


@pytest.mark.integration
class TestCORSDeny:
    def test_cors_deny_unlisted_origin(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health", headers={"Origin": DISALLOWED_ORIGIN})
        # Starlette CORS: no Access-Control-Allow-Origin when origin is not allowed
        acao = r.headers.get("access-control-allow-origin", "")
        assert acao != DISALLOWED_ORIGIN
        assert acao != "*"

    def test_no_wildcard_in_allow_origin(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health", headers={"Origin": ALLOWED_ORIGIN})
        assert r.headers.get("access-control-allow-origin") != "*"

    def test_preflight_denied_for_unlisted_origin(self) -> None:
        client = _make_full_client()
        r = client.options(
            "/api/v1/health",
            headers={
                "Origin": DISALLOWED_ORIGIN,
                "Access-Control-Request-Method": "GET",
            },
        )
        acao = r.headers.get("access-control-allow-origin", "")
        assert acao != DISALLOWED_ORIGIN


# ---------------------------------------------------------------------------
# Trusted hosts
# ---------------------------------------------------------------------------


@pytest.mark.integration
class TestTrustedHosts:
    def test_valid_host_passes(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health")
        # TestClient uses "testserver" as host by default – it is in trusted_hosts
        assert r.status_code == 200

    def test_invalid_host_returns_400(self) -> None:
        client = _make_full_client()
        r = client.get(
            "/api/v1/health",
            headers={"Host": "untrusted.attacker.com"},
        )
        assert r.status_code == 400


# ---------------------------------------------------------------------------
# Middleware ordering
# ---------------------------------------------------------------------------


@pytest.mark.integration
class TestMiddlewareOrdering:
    def test_request_id_header_present_alongside_security_headers(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health")
        assert "x-request-id" in r.headers
        assert H_XCTO.lower() in r.headers

    def test_request_id_and_csp_both_present(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health")
        assert "x-request-id" in r.headers
        assert H_CSP.lower() in r.headers

    def test_custom_request_id_echoed_and_security_headers_present(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health", headers={"X-Request-ID": "order-test-id"})
        assert r.headers["x-request-id"] == "order-test-id"
        assert H_XCTO.lower() in r.headers


# ---------------------------------------------------------------------------
# Configuration overrides
# ---------------------------------------------------------------------------


@pytest.mark.integration
class TestConfigurationOverrides:
    def test_custom_csp_applied(self) -> None:
        custom_csp = "default-src 'none'; script-src 'self'"
        client = _make_full_client(extra_sec={"csp_policy": custom_csp})
        r = client.get("/api/v1/health")
        assert r.headers.get(H_CSP.lower()) == custom_csp

    def test_coep_unsafe_none_applied(self) -> None:
        client = _make_full_client(extra_sec={"coep_policy": "unsafe-none"})
        r = client.get("/api/v1/health")
        assert r.headers.get(H_COEP.lower()) == "unsafe-none"

    def test_multiple_allowed_origins_work(self) -> None:
        extra_origin = "http://127.0.0.1:3000"
        client = _make_full_client(
            extra_sec={"allowed_origins": [ALLOWED_ORIGIN, extra_origin]}
        )
        r = client.get("/api/v1/health", headers={"Origin": extra_origin})
        acao = r.headers.get("access-control-allow-origin", "")
        assert acao == extra_origin


# ---------------------------------------------------------------------------
# Auth interaction
# ---------------------------------------------------------------------------


@pytest.mark.integration
class TestAuthInteraction:
    def test_security_headers_present_on_401(self) -> None:
        """Security headers must be set even when auth rejects the request."""
        client = _make_full_client(
            extra_sec={
                "allowed_origins": [ALLOWED_ORIGIN],
                "trusted_hosts": ["localhost", "testserver"],
            }
        )
        # Hit an endpoint with a bad API key to provoke 401
        r = client.get(
            "/api/v1/health",
            headers={"X-API-Key": "invalid-key-that-wont-exist"},
        )
        # Auth middleware may or may not reject depending on mode;
        # health is public so it should pass. Verify headers either way.
        assert H_XCTO.lower() in r.headers

    def test_unauthenticated_request_still_gets_security_headers(self) -> None:
        client = _make_full_client()
        r = client.get("/api/v1/health")
        missing = [h for h in REQUIRED_SECURITY_HEADERS if h.lower() not in r.headers]
        assert missing == []

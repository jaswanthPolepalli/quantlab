"""Unit tests for SecurityHeadersMiddleware (isolated, no full app stack)."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from quantlab_api.security.config import SecuritySettings
from quantlab_api.security.headers import (
    COEP_REQUIRE_CORP,
    COEP_UNSAFE_NONE,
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
from quantlab_api.security.middleware import SecurityHeadersMiddleware


def _minimal_app(settings: SecuritySettings) -> FastAPI:
    """Return a bare FastAPI app with only SecurityHeadersMiddleware."""
    app = FastAPI()
    app.add_middleware(SecurityHeadersMiddleware, settings=settings)

    @app.get("/")
    async def root() -> dict[str, str]:
        return {"ok": "true"}

    return app


def _sec(**kwargs: object) -> SecuritySettings:
    base: dict[str, object] = {
        "security_enabled": True,
        "security_headers_enabled": True,
        "hsts_enabled": True,
        "allowed_origins": ["http://localhost:3000"],
        "allowed_methods": ["GET"],
        "allowed_headers": ["Content-Type"],
        "allow_credentials": True,
        "cors_max_age": 600,
        "trusted_hosts": ["localhost", "testserver"],
        "csp_policy": "default-src 'self'",
        "coep_policy": "require-corp",
    }
    base.update(kwargs)
    return SecuritySettings(**base)  # type: ignore[arg-type]


@pytest.mark.unit
class TestSecurityHeadersMiddlewareIsolated:
    def _client(self, **kwargs: object) -> TestClient:
        s = _sec(**kwargs)
        return TestClient(_minimal_app(s), raise_server_exceptions=True)

    def test_x_content_type_options_present(self) -> None:
        r = self._client().get("/")
        assert r.headers.get(H_XCTO.lower()) == "nosniff"

    def test_x_frame_options_present(self) -> None:
        r = self._client().get("/")
        assert r.headers.get(H_XFO.lower()) == "DENY"

    def test_referrer_policy_present(self) -> None:
        r = self._client().get("/")
        assert r.headers.get(H_RP.lower()) == "strict-origin-when-cross-origin"

    def test_permissions_policy_present(self) -> None:
        r = self._client().get("/")
        pp = r.headers.get(H_PP.lower(), "")
        assert "camera=()" in pp

    def test_csp_present(self) -> None:
        r = self._client().get("/")
        assert r.headers.get(H_CSP.lower()) == "default-src 'self'"

    def test_coop_present(self) -> None:
        r = self._client().get("/")
        assert r.headers.get(H_COOP.lower()) == "same-origin"

    def test_corp_present(self) -> None:
        r = self._client().get("/")
        assert r.headers.get(H_CORP.lower()) == "same-origin"

    def test_coep_require_corp(self) -> None:
        r = self._client(coep_policy=COEP_REQUIRE_CORP).get("/")
        assert r.headers.get(H_COEP.lower()) == COEP_REQUIRE_CORP

    def test_coep_unsafe_none(self) -> None:
        r = self._client(coep_policy=COEP_UNSAFE_NONE).get("/")
        assert r.headers.get(H_COEP.lower()) == COEP_UNSAFE_NONE

    def test_hsts_present_when_enabled(self) -> None:
        r = self._client(hsts_enabled=True).get("/")
        assert H_HSTS.lower() in r.headers

    def test_hsts_absent_when_disabled(self) -> None:
        r = self._client(hsts_enabled=False).get("/")
        assert H_HSTS.lower() not in r.headers

    def test_no_headers_when_disabled(self) -> None:
        r = self._client(security_headers_enabled=False).get("/")
        for h in (H_XCTO, H_XFO, H_CSP, H_COOP, H_CORP, H_COEP):
            assert h.lower() not in r.headers

    def test_custom_csp_policy_applied(self) -> None:
        custom = "default-src 'none'; script-src 'self'"
        r = self._client(csp_policy=custom).get("/")
        assert r.headers.get(H_CSP.lower()) == custom

    def test_does_not_overwrite_existing_header(self) -> None:
        """A pre-set CSP by the route handler must not be overwritten."""
        app = FastAPI()
        s = _sec()
        app.add_middleware(SecurityHeadersMiddleware, settings=s)

        @app.get("/special")
        async def special_route() -> dict[str, str]:
            from fastapi.responses import JSONResponse

            resp = JSONResponse({"ok": "true"})
            resp.headers[H_CSP] = "default-src 'none'"
            return resp  # type: ignore[return-value]

        client = TestClient(app, raise_server_exceptions=True)
        r = client.get("/special")
        assert r.headers.get(H_CSP.lower()) == "default-src 'none'"

    def test_headers_present_on_4xx_response(self) -> None:
        r = self._client().get("/not-a-real-route")
        assert r.status_code == 404
        assert H_XCTO.lower() in r.headers

    def test_headers_present_on_every_route(self) -> None:
        client = self._client()
        for _ in range(3):
            r = client.get("/")
            assert H_XCTO.lower() in r.headers

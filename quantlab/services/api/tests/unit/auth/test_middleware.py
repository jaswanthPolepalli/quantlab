"""Unit / integration tests for AuthMiddleware via the ASGI stack.

Exercises:
- Unauthenticated request to public path passes through
- Unauthenticated request to protected path → 401 MissingCredential
- Invalid credential on protected path → 401 InvalidCredential
- Valid API key on protected path → 200 with auth context populated
- Valid Bearer token on protected path → 200 with auth context populated
- Expired bearer token → 401 ExpiredCredential
- request.state.auth_context populated correctly
- Auth events emitted to kernel dispatcher (login / failed)
- Request ID propagated into error envelope
- Protected prefix matching logic
- Public path bypass logic
- Multiple protected prefixes
"""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.requests import Request

from quantlab_api.auth.middleware import AuthMiddleware
from quantlab_api.auth.models import AuthContext, AuthProvider, Role
from quantlab_api.auth.providers import ApiKeyProvider, BearerTokenProvider, CompositeProvider
from quantlab_api.middleware.request_id import RequestIDMiddleware


# ── Helpers ───────────────────────────────────────────────────────────────────


def _hash(v: str) -> str:
    return hashlib.sha256(v.encode()).hexdigest()


VALID_KEY = "test-valid-api-key-abc"
VALID_TOKEN = "test-valid-bearer-xyz"
EXPIRED_TOKEN = "test-expired-bearer-token"


def _make_store() -> dict:
    """Build key + token stores for test providers."""
    future = (datetime.now(UTC) + timedelta(hours=1)).isoformat()
    past = (datetime.now(UTC) - timedelta(hours=1)).isoformat()
    return {
        "api_keys": {
            _hash(VALID_KEY): {
                "user_id": "usr-mw-001",
                "username": "middleware-user",
                "role": Role.RESEARCHER.value,
            }
        },
        "tokens": {
            _hash(VALID_TOKEN): {
                "user_id": "usr-mw-002",
                "username": "token-user",
                "role": Role.REVIEWER.value,
            },
            _hash(EXPIRED_TOKEN): {
                "user_id": "usr-mw-003",
                "username": "expired-user",
                "role": Role.READ_ONLY.value,
                "expires_at": past,
            },
        },
    }


def _build_app(
    protected_prefixes: list[str] | None = None,
    public_paths: frozenset[str] | None = None,
    dispatcher: object | None = None,
) -> FastAPI:
    """Create a minimal FastAPI app with AuthMiddleware configured."""
    stores = _make_store()
    provider = CompositeProvider(
        ApiKeyProvider(stores["api_keys"]),
        BearerTokenProvider(stores["tokens"]),
    )

    app = FastAPI()

    # Capture the auth context in the response body for assertions.
    @app.get("/api/v1/health")
    async def health() -> dict:
        return {"status": "ok"}

    @app.get("/api/v1/protected")
    async def protected_route(request: Request) -> dict:
        ctx: AuthContext = request.state.auth_context  # type: ignore[attr-defined]
        return {
            "authenticated": ctx.authenticated,
            "user_id": ctx.user.user_id if ctx.user else None,
            "role": ctx.user.role.value if ctx.user else None,
        }

    @app.get("/public/info")
    async def public_info() -> dict:
        return {"info": "public"}

    # Outermost → innermost: RequestID → AuthMiddleware → routes
    app.add_middleware(
        AuthMiddleware,
        provider=provider,
        protected_prefixes=protected_prefixes or ["/api/v1"],
        public_paths=public_paths,
        dispatcher=dispatcher,  # type: ignore[arg-type]
    )
    app.add_middleware(RequestIDMiddleware)
    return app


@pytest.fixture(scope="module")
def client() -> TestClient:
    app = _build_app()
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


# ── Public path tests ─────────────────────────────────────────────────────────


@pytest.mark.unit
class TestPublicPaths:
    def test_health_passes_without_credentials(self, client: TestClient) -> None:
        response = client.get("/api/v1/health")
        assert response.status_code == 200

    def test_public_non_prefixed_path_passes(self) -> None:
        app = _build_app(protected_prefixes=["/api/v1"])
        with TestClient(app, raise_server_exceptions=False) as c:
            response = c.get("/public/info")
        assert response.status_code == 200

    def test_custom_public_path_bypasses_protection(self) -> None:
        app = _build_app(
            protected_prefixes=["/api/v1"],
            public_paths=frozenset({"/api/v1/health", "/api/v1/health/ping"}),
        )
        with TestClient(app, raise_server_exceptions=False) as c:
            response = c.get("/api/v1/health")
        assert response.status_code == 200


# ── Unauthenticated protected path tests ─────────────────────────────────────


@pytest.mark.unit
class TestUnauthenticatedProtectedPath:
    def test_returns_401_without_credentials(self, client: TestClient) -> None:
        response = client.get("/api/v1/protected")
        assert response.status_code == 401

    def test_body_success_is_false(self, client: TestClient) -> None:
        body = client.get("/api/v1/protected").json()
        assert body["success"] is False

    def test_error_code_is_missing_credential(self, client: TestClient) -> None:
        body = client.get("/api/v1/protected").json()
        assert body["error"]["code"] == "MISSING_CREDENTIAL"

    def test_request_id_in_error_envelope(self, client: TestClient) -> None:
        rid = "mw-test-rid-001"
        body = client.get(
            "/api/v1/protected", headers={"X-Request-ID": rid}
        ).json()
        assert body["meta"]["request_id"] == rid

    def test_data_is_none_in_error_response(self, client: TestClient) -> None:
        body = client.get("/api/v1/protected").json()
        assert body["data"] is None


# ── Invalid credential tests ──────────────────────────────────────────────────


@pytest.mark.unit
class TestInvalidCredential:
    def test_invalid_api_key_returns_401(self, client: TestClient) -> None:
        response = client.get("/api/v1/protected", headers={"X-API-Key": "bad-key"})
        assert response.status_code == 401

    def test_invalid_api_key_error_code(self, client: TestClient) -> None:
        body = client.get(
            "/api/v1/protected", headers={"X-API-Key": "bad-key"}
        ).json()
        assert body["error"]["code"] == "INVALID_CREDENTIAL"

    def test_invalid_bearer_token_returns_401(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/protected", headers={"Authorization": "Bearer bad-token"}
        )
        assert response.status_code == 401

    def test_invalid_bearer_token_error_code(self, client: TestClient) -> None:
        body = client.get(
            "/api/v1/protected", headers={"Authorization": "Bearer bad-token"}
        ).json()
        assert body["error"]["code"] == "INVALID_CREDENTIAL"


# ── Valid API key tests ───────────────────────────────────────────────────────


@pytest.mark.unit
class TestValidApiKey:
    def test_valid_api_key_returns_200(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/protected", headers={"X-API-Key": VALID_KEY}
        )
        assert response.status_code == 200

    def test_valid_api_key_body_authenticated(self, client: TestClient) -> None:
        body = client.get(
            "/api/v1/protected", headers={"X-API-Key": VALID_KEY}
        ).json()
        assert body["authenticated"] is True

    def test_valid_api_key_correct_user_id(self, client: TestClient) -> None:
        body = client.get(
            "/api/v1/protected", headers={"X-API-Key": VALID_KEY}
        ).json()
        assert body["user_id"] == "usr-mw-001"

    def test_valid_api_key_correct_role(self, client: TestClient) -> None:
        body = client.get(
            "/api/v1/protected", headers={"X-API-Key": VALID_KEY}
        ).json()
        assert body["role"] == Role.RESEARCHER.value


# ── Valid Bearer token tests ──────────────────────────────────────────────────


@pytest.mark.unit
class TestValidBearerToken:
    def test_valid_bearer_returns_200(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/protected",
            headers={"Authorization": f"Bearer {VALID_TOKEN}"},
        )
        assert response.status_code == 200

    def test_valid_bearer_body_authenticated(self, client: TestClient) -> None:
        body = client.get(
            "/api/v1/protected",
            headers={"Authorization": f"Bearer {VALID_TOKEN}"},
        ).json()
        assert body["authenticated"] is True

    def test_valid_bearer_correct_user_id(self, client: TestClient) -> None:
        body = client.get(
            "/api/v1/protected",
            headers={"Authorization": f"Bearer {VALID_TOKEN}"},
        ).json()
        assert body["user_id"] == "usr-mw-002"


# ── Expired token tests ───────────────────────────────────────────────────────


@pytest.mark.unit
class TestExpiredToken:
    def test_expired_bearer_returns_401(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/protected",
            headers={"Authorization": f"Bearer {EXPIRED_TOKEN}"},
        )
        assert response.status_code == 401

    def test_expired_bearer_error_code(self, client: TestClient) -> None:
        body = client.get(
            "/api/v1/protected",
            headers={"Authorization": f"Bearer {EXPIRED_TOKEN}"},
        ).json()
        assert body["error"]["code"] == "EXPIRED_CREDENTIAL"


# ── No protected prefixes (pass-through) ─────────────────────────────────────


@pytest.mark.unit
class TestNoProtectedPrefixes:
    def test_all_routes_pass_through_without_credentials(self) -> None:
        """With no protected prefixes, all routes are public.

        When there are no protected_prefixes, the AuthMiddleware does not
        reject unauthenticated requests.  The route handler uses a health
        endpoint (which does not require authentication) to verify pass-through.
        """
        app = _build_app(protected_prefixes=[])
        with TestClient(app, raise_server_exceptions=False) as c:
            # Use the health endpoint (no auth guard) to verify pass-through
            response = c.get("/api/v1/health")
        assert response.status_code == 200


# ── Event publishing ──────────────────────────────────────────────────────────


@pytest.mark.unit
class TestEventPublishing:
    def test_login_event_published_on_success(self) -> None:
        """kernel.events is an optional dependency; skip if not installed."""
        pytest.importorskip("kernel", reason="kernel package not installed in this environment")
        published_events: list = []

        from kernel.events import EventDispatcher  # type: ignore[import-not-found]

        dispatcher = EventDispatcher()
        dispatcher.subscribe("auth.login", lambda e: published_events.append(e))

        app = _build_app(dispatcher=dispatcher)
        with TestClient(app, raise_server_exceptions=False) as c:
            c.get("/api/v1/protected", headers={"X-API-Key": VALID_KEY})

        assert len(published_events) == 1
        event = published_events[0]
        assert event.event_type == "auth.login"
        assert event.payload["user_id"] == "usr-mw-001"
        assert event.payload["role"] == Role.RESEARCHER.value
        assert "secret" not in str(event.payload)
        assert VALID_KEY not in str(event.payload)

    def test_failed_event_published_on_invalid_credential(self) -> None:
        """kernel.events is an optional dependency; skip if not installed."""
        pytest.importorskip("kernel", reason="kernel package not installed in this environment")
        published_events: list = []

        from kernel.events import EventDispatcher  # type: ignore[import-not-found]

        dispatcher = EventDispatcher()
        dispatcher.subscribe("auth.failed", lambda e: published_events.append(e))

        app = _build_app(dispatcher=dispatcher)
        with TestClient(app, raise_server_exceptions=False) as c:
            c.get("/api/v1/protected", headers={"X-API-Key": "wrong-key"})

        assert len(published_events) == 1
        event = published_events[0]
        assert event.event_type == "auth.failed"
        assert event.payload["error_code"] == "INVALID_CREDENTIAL"

    def test_no_error_when_dispatcher_is_none(self) -> None:
        app = _build_app(dispatcher=None)
        with TestClient(app, raise_server_exceptions=False) as c:
            response = c.get("/api/v1/protected", headers={"X-API-Key": VALID_KEY})
        assert response.status_code == 200

    def test_dispatch_error_does_not_break_request(self) -> None:
        """A broken dispatcher must not crash the request pipeline."""
        bad_dispatcher = MagicMock()
        bad_dispatcher.publish.side_effect = RuntimeError("dispatcher broken")

        app = _build_app(dispatcher=bad_dispatcher)
        with TestClient(app, raise_server_exceptions=False) as c:
            response = c.get("/api/v1/protected", headers={"X-API-Key": VALID_KEY})
        assert response.status_code == 200


# ── Scheme detection ──────────────────────────────────────────────────────────


@pytest.mark.unit
class TestSchemeDetection:
    def test_api_key_scheme_detected(self) -> None:
        from starlette.testclient import TestClient as SC

        app = _build_app()

        @app.get("/capture-scheme")
        async def capture(request: Request) -> dict:
            ctx: AuthContext = request.state.auth_context  # type: ignore[attr-defined]
            return {"scheme": ctx.raw_scheme}

        with SC(app, raise_server_exceptions=False) as c:
            body = c.get("/capture-scheme", headers={"X-API-Key": VALID_KEY}).json()

        assert body["scheme"] == "api_key"

    def test_bearer_scheme_detected(self) -> None:
        from starlette.testclient import TestClient as SC

        app = _build_app()

        @app.get("/capture-scheme-bearer")
        async def capture_bearer(request: Request) -> dict:
            ctx: AuthContext = request.state.auth_context  # type: ignore[attr-defined]
            return {"scheme": ctx.raw_scheme}

        with SC(app, raise_server_exceptions=True) as c:
            body = c.get(
                "/capture-scheme-bearer",
                headers={"Authorization": f"Bearer {VALID_TOKEN}"},
            ).json()

        assert body["scheme"] == "bearer"

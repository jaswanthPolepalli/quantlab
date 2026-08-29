"""Authentication middleware for the QuantLab API.

:class:`AuthMiddleware` sits between the CORS middleware and the route
handlers.  It:

1. Extracts and validates the incoming credential via the configured
   :class:`~quantlab_api.auth.providers.AuthProviderBase`.
2. Populates ``request.state.auth_context`` with an
   :class:`~quantlab_api.auth.models.AuthContext`.
3. Publishes ``auth.login``, ``auth.failed``, or ``auth.logout`` events via
   the kernel event dispatcher (when one is available).
4. On authentication failure, returns a structured ``ApiResponse`` error
   envelope using the existing error-handler helpers instead of raising
   unhandled exceptions.

Middleware is intentionally **not** a hard-rejection gate by itself.
Routes that require authentication use the dependency-injection guards in
:mod:`quantlab_api.auth.dependencies`.  This design lets public/health
routes pass through without credentials.

Configuration
-------------
``AuthMiddleware`` is constructed with:

- ``provider`` – the root :class:`~quantlab_api.auth.providers.AuthProviderBase`.
- ``protected_prefixes`` – optional list of path prefixes that are **always**
  rejected when unauthenticated (e.g. ``["/api/v1"]``).  Defaults to ``[]``
  (all routes pass through; guards are applied at the dependency level).
- ``dispatcher`` – optional kernel :class:`~kernel.events.EventDispatcher`
  for event publishing.  ``None`` disables event publishing.
- ``public_paths`` – explicit set of paths exempt from ``protected_prefixes``
  (e.g. ``{"/api/v1/health", "/api/v1/health/ping"}``).

Event schema
------------
All auth events use ``source="quantlab_api.auth"`` and the payload carries:

``auth.login``
    ``{"user_id": str, "role": str, "provider": str}``

``auth.failed``
    ``{"error_code": str, "path": str, "method": str}``

``auth.logout``
    Not emitted by this middleware (session-level, future feature).
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from quantlab_api.auth.exceptions import AuthenticationError, MissingCredentialError
from quantlab_api.auth.models import AuthContext
from quantlab_api.auth.providers import AuthProviderBase
from quantlab_api.models.common import ApiResponse

if TYPE_CHECKING:
    from kernel.events import EventDispatcher

logger = logging.getLogger(__name__)

# Default paths that are always public (never require authentication).
_DEFAULT_PUBLIC_PATHS: frozenset[str] = frozenset(
    {
        "/api/v1/health",
        "/api/v1/health/ping",
        "/api/v1/health/ready",
        "/docs",
        "/redoc",
        "/openapi.json",
    }
)


class AuthMiddleware(BaseHTTPMiddleware):
    """ASGI middleware that authenticates every request and populates auth context.

    Parameters
    ----------
    app:
        The ASGI application (passed by Starlette).
    provider:
        The authentication provider to use for credential validation.
    protected_prefixes:
        Path prefixes that trigger hard-rejection of unauthenticated requests.
        Empty list means all paths are passed through (guards enforced at
        dependency level).
    public_paths:
        Paths that are always exempt from ``protected_prefixes`` enforcement.
        Defaults to health and docs endpoints.
    dispatcher:
        Optional kernel event dispatcher for publishing auth events.
        ``None`` disables event publishing silently.
    """

    def __init__(
        self,
        app: Any,
        *,
        provider: AuthProviderBase,
        protected_prefixes: list[str] | None = None,
        public_paths: frozenset[str] | None = None,
        dispatcher: "EventDispatcher | None" = None,
    ) -> None:
        super().__init__(app)
        self._provider = provider
        self._protected_prefixes = protected_prefixes or []
        self._public_paths = public_paths if public_paths is not None else _DEFAULT_PUBLIC_PATHS
        self._dispatcher = dispatcher

    # ── Main dispatch ─────────────────────────────────────────────────────────

    async def dispatch(self, request: Request, call_next: Any) -> Response:
        path = request.url.path

        # ── Attempt authentication ────────────────────────────────────────────
        auth_ctx: AuthContext
        auth_error: AuthenticationError | None = None

        try:
            user = self._provider.authenticate(request)
            auth_ctx = AuthContext(
                user=user,
                authenticated=True,
                provider=user.provider,
                raw_scheme=self._detect_scheme(request),
            )
            self._publish_login(user.user_id, user.role.value, user.provider.value, path)

        except MissingCredentialError:
            # No credential present – anonymous context, not an error yet.
            auth_ctx = AuthContext(authenticated=False)

        except AuthenticationError as exc:
            # Credential present but invalid / expired.
            auth_error = exc
            auth_ctx = AuthContext(authenticated=False)
            self._publish_failed(exc.error_code, path, request.method)

        # Attach context to request state (available via dependencies).
        request.state.auth_context = auth_ctx

        # ── Hard-reject protected paths when not authenticated ────────────────
        if not auth_ctx.authenticated:
            if self._is_protected(path):
                error_to_raise = auth_error or MissingCredentialError()
                return self._error_response(error_to_raise, request)

        return await call_next(request)  # type: ignore[arg-type, return-value]

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _is_protected(self, path: str) -> bool:
        """Return True when *path* requires authentication."""
        if path in self._public_paths:
            return False
        return any(path.startswith(prefix) for prefix in self._protected_prefixes)

    @staticmethod
    def _detect_scheme(request: Request) -> str | None:
        """Return the raw auth scheme from the request headers."""
        if "X-API-Key" in request.headers:
            return "api_key"
        auth = request.headers.get("Authorization", "")
        if auth.startswith("Bearer "):
            return "bearer"
        return None

    def _error_response(self, exc: AuthenticationError, request: Request) -> JSONResponse:
        """Convert *exc* to a structured ``ApiResponse`` JSON error envelope."""
        request_id: str = getattr(request.state, "request_id", "unknown")
        logger.warning(
            "Auth rejected %s %s — %s [request_id=%s]",
            request.method,
            request.url.path,
            exc.error_code,
            request_id,
        )
        envelope = ApiResponse.fail(code=exc.error_code, message=exc.message)
        envelope.meta.request_id = request_id
        return JSONResponse(
            status_code=exc.status_code,
            content=envelope.model_dump(mode="json"),
        )

    # ── Event publishing ──────────────────────────────────────────────────────

    def _publish_login(
        self, user_id: str, role: str, provider: str, path: str
    ) -> None:
        self._emit("auth.login", {"user_id": user_id, "role": role, "provider": provider})

    def _publish_failed(self, error_code: str, path: str, method: str) -> None:
        self._emit(
            "auth.failed",
            {"error_code": error_code, "path": path, "method": method},
        )

    def _emit(self, event_type: str, payload: dict[str, Any]) -> None:
        """Publish a kernel event; silently ignore any dispatch errors."""
        if self._dispatcher is None:
            return
        try:
            from kernel.events.base import Event

            event = Event(
                event_type=event_type,
                source="quantlab_api.auth",
                payload=payload,
            )
            self._dispatcher.publish(event)
        except Exception as exc:  # noqa: BLE001
            # Event dispatch must never break the request pipeline.
            logger.debug("Auth event publish failed: %s", exc)

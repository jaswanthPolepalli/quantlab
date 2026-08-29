"""Security-headers ASGI middleware.

:class:`SecurityHeadersMiddleware` injects the full set of HTTP security
headers (defined in :mod:`~quantlab_api.security.headers`) into **every**
response, regardless of the route or status code.

Integration with the middleware stack
--------------------------------------
Starlette/FastAPI processes ``add_middleware`` calls in *reverse* order.  The
registration order in ``create_app()`` must be:

1. ``CORSMiddleware``           – outermost (first to run on ingress)
2. ``TrustedHostMiddleware``    – rejects bad ``Host`` headers early
3. ``SecurityHeadersMiddleware``– injects security headers
4. ``RequestIDMiddleware``      – attaches request-ID
5. ``AuthMiddleware``           – innermost (closest to route handlers)

Because ``add_middleware`` prepends each middleware, the call order in
``create_app()`` is the **reverse** of the above list.

Logging
-------
Security violations (trusted-host rejection) are logged at WARNING level.
No secrets are ever included in log output.
"""

from __future__ import annotations

import logging
from typing import Any

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from quantlab_api.security.config import SecuritySettings, get_security_settings
from quantlab_api.security.headers import build_headers

logger = logging.getLogger(__name__)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """ASGI middleware that appends HTTP security headers to every response.

    Headers are built once during construction from :class:`SecuritySettings`
    and cached for the lifetime of the process.  A settings override can be
    injected via the *settings* constructor parameter (used in tests).

    Parameters
    ----------
    app:
        The inner ASGI application.
    settings:
        Optional :class:`~quantlab_api.security.config.SecuritySettings`
        override.  When ``None``, the cached singleton from
        :func:`~quantlab_api.security.config.get_security_settings` is used.
    """

    def __init__(self, app: Any, *, settings: SecuritySettings | None = None) -> None:
        super().__init__(app)
        resolved = settings if settings is not None else get_security_settings()
        self._headers: dict[str, str] = build_headers(resolved)
        self._enabled: bool = resolved.security_enabled and resolved.security_headers_enabled

        if self._enabled:
            logger.debug(
                "SecurityHeadersMiddleware: injecting %d header(s): %s",
                len(self._headers),
                ", ".join(self._headers.keys()),
            )
        else:
            logger.warning(
                "SecurityHeadersMiddleware: security headers are DISABLED. "
                "Do not deploy to production with this configuration."
            )

    async def dispatch(self, request: Request, call_next: Any) -> Response:
        """Pass the request through and append security headers to the response."""
        response: Response = await call_next(request)  # type: ignore[arg-type]

        if self._enabled:
            for header_name, header_value in self._headers.items():
                # Do not overwrite headers already set by route handlers
                if header_name not in response.headers:
                    response.headers[header_name] = header_value

        return response

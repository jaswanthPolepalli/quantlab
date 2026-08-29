"""Global exception handler middleware.

Converts any unhandled exception into a structured ApiResponse envelope,
preventing raw tracebacks from leaking to clients in production.

Registered in ``create_app()`` via ``app.add_exception_handler``.
"""

from __future__ import annotations

import traceback
from http import HTTPStatus
from typing import TYPE_CHECKING

from fastapi import Request
from fastapi.responses import JSONResponse

from quantlab_api.core.logging import get_logger
from quantlab_api.models.common import ApiResponse

if TYPE_CHECKING:
    pass

logger = get_logger(__name__)


# ── Public error codes ────────────────────────────────────────────────────────

_STATUS_CODE_MAP: dict[int, str] = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    422: "VALIDATION_ERROR",
    429: "RATE_LIMITED",
    500: "INTERNAL_SERVER_ERROR",
    502: "BAD_GATEWAY",
    503: "SERVICE_UNAVAILABLE",
    504: "GATEWAY_TIMEOUT",
}


def _error_code_for_status(status: int) -> str:
    return _STATUS_CODE_MAP.get(status, "INTERNAL_SERVER_ERROR")


# ── Starlette HTTPException (import at module level for handler registration) ─

def _import_starlette_http_exception() -> type:
    """Return starlette.exceptions.HTTPException for integer-status handlers."""
    from starlette.exceptions import HTTPException as StarletteHTTPException
    return StarletteHTTPException


# ── AuthenticationError handler ──────────────────────────────────────────────


async def auth_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle :class:`~quantlab_api.auth.exceptions.AuthenticationError` subclasses.

    Converts authentication/authorisation failures raised inside route handlers
    (e.g. from ``get_current_user`` dependency) into structured ApiResponse
    envelopes with the correct HTTP status code (401 or 403).
    """
    from quantlab_api.auth.exceptions import AuthenticationError as _AuthError

    if not isinstance(exc, _AuthError):
        return await unhandled_exception_handler(request, exc)

    request_id: str = getattr(request.state, "request_id", "unknown")
    logger.warning(
        "Auth error on %s %s — %s [request_id=%s]",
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


# ── FastAPI HTTPException handler ─────────────────────────────────────────────


async def http_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle FastAPI/Starlette ``HTTPException`` and return structured JSON.

    Handles both ``fastapi.exceptions.HTTPException`` and
    ``starlette.exceptions.HTTPException`` (raised by Starlette's router
    when no route matches, e.g. 404 Not Found).
    """
    from fastapi.exceptions import HTTPException
    from starlette.exceptions import HTTPException as StarletteHTTPException

    if not isinstance(exc, (HTTPException, StarletteHTTPException)):
        return await unhandled_exception_handler(request, exc)

    status_code: int = exc.status_code
    detail: str = str(exc.detail) if exc.detail else HTTPStatus(status_code).phrase

    request_id: str = getattr(request.state, "request_id", "unknown")
    logger.warning(
        "HTTP %s on %s %s — %s [request_id=%s]",
        status_code,
        request.method,
        request.url.path,
        detail,
        request_id,
    )

    envelope = ApiResponse.fail(
        code=_error_code_for_status(status_code),
        message=detail,
    )
    # Embed request_id into the meta so clients can correlate
    envelope.meta.request_id = request_id

    return JSONResponse(
        status_code=status_code,
        content=envelope.model_dump(mode="json"),
    )


# ── RequestValidationError handler ───────────────────────────────────────────


async def validation_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle Pydantic ``RequestValidationError`` with field-level details."""
    from fastapi.exceptions import RequestValidationError

    if not isinstance(exc, RequestValidationError):
        return await unhandled_exception_handler(request, exc)

    request_id: str = getattr(request.state, "request_id", "unknown")
    errors = exc.errors()

    # Build a compact, client-safe representation of validation failures.
    field_errors: list[dict[str, object]] = []
    for err in errors:
        location = " → ".join(str(p) for p in err["loc"])
        field_errors.append(
            {
                "field": location,
                "message": err["msg"],
                "type": err["type"],
            }
        )

    logger.warning(
        "Validation error on %s %s — %d field(s) invalid [request_id=%s]",
        request.method,
        request.url.path,
        len(field_errors),
        request_id,
    )

    envelope = ApiResponse.fail(
        code="VALIDATION_ERROR",
        message=f"Request validation failed: {len(field_errors)} field(s) invalid.",
    )
    # Attach field-level detail safely
    if envelope.error is not None:
        envelope.error.details = {"fields": field_errors}  # type: ignore[assignment]
    envelope.meta.request_id = request_id

    return JSONResponse(
        status_code=422,
        content=envelope.model_dump(mode="json"),
    )


# ── Catch-all unhandled exception handler ────────────────────────────────────


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all handler for any unexpected exception.

    - Logs the full traceback server-side with severity ERROR.
    - Returns a safe, opaque 500 to clients (no traceback or internal detail).
    - Embeds ``request_id`` in the response meta for correlation.
    """
    request_id: str = getattr(request.state, "request_id", "unknown")

    # Full traceback goes to server logs only — never to the client.
    logger.error(
        "Unhandled exception on %s %s [request_id=%s]\n%s",
        request.method,
        request.url.path,
        request_id,
        traceback.format_exc(),
    )

    envelope = ApiResponse.fail(
        code="INTERNAL_SERVER_ERROR",
        message="An unexpected server error occurred. Please try again later.",
    )
    envelope.meta.request_id = request_id

    return JSONResponse(
        status_code=500,
        content=envelope.model_dump(mode="json"),
    )

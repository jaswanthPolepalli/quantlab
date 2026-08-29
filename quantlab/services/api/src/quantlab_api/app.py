"""FastAPI application factory."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.exceptions import HTTPException, RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from quantlab_api import __description__, __title__, __version__
from quantlab_api.auth.providers import build_provider_from_settings
from quantlab_api.core.config import get_settings
from quantlab_api.core.logging import configure_logging, get_logger
from starlette.exceptions import HTTPException as StarletteHTTPException

from quantlab_api.auth.exceptions import AuthenticationError
from quantlab_api.middleware.error_handler import (
    auth_exception_handler,
    http_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from quantlab_api.middleware.request_id import RequestIDMiddleware
from quantlab_api.routers import (
    health,
    dashboard,
    datasets,
    evidence,
    evidence_explorer,
    experiments,
    knowledge,
    knowledge_explorer,
    notifications,
    reports,
    research,
    validations,
)
from quantlab_api.security.config import get_security_settings
from quantlab_api.security.cors import build_cors_kwargs
from quantlab_api.security.middleware import SecurityHeadersMiddleware

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan context manager."""
    settings = get_settings()
    configure_logging(settings)
    logger.info(
        "Starting %s v%s in %s mode",
        settings.app_name,
        settings.app_version,
        settings.environment,
    )
    yield
    logger.info("Shutting down %s", settings.app_name)


def create_app() -> FastAPI:
    """Application factory - creates and configures the FastAPI app."""
    settings = get_settings()
    sec_settings = get_security_settings()

    app = FastAPI(
        title=__title__,
        description=__description__,
        version=__version__,
        docs_url="/docs" if settings.is_development else None,
        redoc_url="/redoc" if settings.is_development else None,
        openapi_url="/openapi.json" if settings.is_development else None,
        lifespan=lifespan,
        default_response_class=JSONResponse,
    )

    # -- Global exception handlers (registered before middleware) --
    # Register starlette.exceptions.HTTPException first (covers 404 from router not_found)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(HTTPException, http_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, validation_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(AuthenticationError, auth_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_exception_handler)

    # ── Middleware registration (add_middleware prepends – last added = outermost) ──
    #
    # Desired runtime order (outermost → innermost):
    #   1. CORSMiddleware             – handles preflight, sets Access-Control-* headers
    #   2. TrustedHostMiddleware      – rejects invalid Host headers early
    #   3. SecurityHeadersMiddleware  – appends security response headers
    #   4. RequestIDMiddleware        – attaches X-Request-ID
    #   5. AuthMiddleware             – validates credentials (innermost)
    #
    # Because add_middleware *prepends*, we register in reverse order:

    # 5 – Auth (registered first → innermost)
    from quantlab_api.auth.middleware import AuthMiddleware

    auth_provider = build_provider_from_settings(settings)
    app.add_middleware(
        AuthMiddleware,
        provider=auth_provider,
        protected_prefixes=getattr(settings, "auth_protected_prefixes", []),
    )

    # 4 – RequestID
    app.add_middleware(RequestIDMiddleware)

    # 3 – Security headers
    app.add_middleware(SecurityHeadersMiddleware, settings=sec_settings)

    # 2 – Trusted hosts
    if sec_settings.security_enabled and sec_settings.trusted_hosts:
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=sec_settings.trusted_hosts,
        )

    # 1 – CORS (registered last → outermost)
    app.add_middleware(CORSMiddleware, **build_cors_kwargs(sec_settings))  # type: ignore[arg-type]

    # -- Routers --
    prefix = settings.api_prefix
    app.include_router(health.router, prefix=prefix)
    app.include_router(dashboard.router, prefix=prefix)
    app.include_router(datasets.router, prefix=prefix)
    app.include_router(evidence.router, prefix=prefix)
    app.include_router(evidence_explorer.router, prefix=prefix)
    app.include_router(experiments.router, prefix=prefix)
    app.include_router(knowledge.router, prefix=prefix)
    app.include_router(knowledge_explorer.router, prefix=prefix)
    app.include_router(notifications.router, prefix=prefix)
    app.include_router(reports.router, prefix=prefix)
    app.include_router(research.router, prefix=prefix)
    app.include_router(validations.router, prefix=prefix)

    return app

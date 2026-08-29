"""Health check router.

Provides liveness and readiness endpoints for infrastructure monitoring.
"""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from quantlab_api import __version__
from quantlab_api.models.common import ApiResponse

router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "",
    summary="Liveness probe",
    description="Returns 200 if the API process is alive.",
    response_model=ApiResponse[dict[str, str]],
)
async def health_check() -> ApiResponse[dict[str, str]]:
    """Liveness probe - always returns ok if the process is running."""
    return ApiResponse.ok(
        {
            "status": "ok",
            "version": __version__,
            "timestamp": datetime.now(UTC).isoformat(),
        }
    )


@router.get(
    "/ready",
    summary="Readiness probe",
    description="Returns 200 if the API is ready to serve traffic.",
    response_model=ApiResponse[dict[str, str]],
)
async def readiness_check() -> ApiResponse[dict[str, str]]:
    """Readiness probe - verifies dependencies are available."""
    # M003: No real dependencies yet. Returns ok.
    return ApiResponse.ok(
        {
            "status": "ready",
            "version": __version__,
            "timestamp": datetime.now(UTC).isoformat(),
        }
    )


@router.get(
    "/ping",
    summary="Ping",
    description="Minimal ping endpoint for load balancer health checks.",
    response_class=JSONResponse,
)
async def ping() -> dict[str, str]:
    """Minimal ping - used by load balancers."""
    return {"ping": "pong"}

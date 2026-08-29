"""Notifications router.

Provides notification endpoints.

Endpoints
---------
GET /api/v1/notifications     – list all notifications for the current user
"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from quantlab_api.auth.dependencies import get_current_user
from quantlab_api.auth.models import CurrentUser
from quantlab_api.models.common import ApiResponse

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get(
    "",
    summary="List notifications",
    description="Returns all notifications for the authenticated user.",
    response_model=ApiResponse[list],
)
async def list_notifications(
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return user notifications. Empty list until notification backend is wired."""
    return ApiResponse.ok([])

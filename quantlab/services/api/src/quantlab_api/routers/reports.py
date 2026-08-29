"""Reports router.

Provides research report endpoints backed by the in-process report store.

Endpoints
---------
GET /api/v1/reports           – paginated list
GET /api/v1/reports/{id}      – single report
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from quantlab_api.auth.dependencies import get_current_user
from quantlab_api.auth.models import CurrentUser
from quantlab_api.models.common import ApiResponse
from quantlab_api.services.report_store import get_report, list_reports as _list_reports

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get(
    "",
    summary="List reports",
    description="Returns a paginated list of research reports.",
    response_model=ApiResponse[dict],
)
async def list_reports(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return paginated report list from the report store."""
    all_r = _list_reports(page_size=10_000)
    total = len(all_r)
    start = (page - 1) * page_size
    page_items = all_r[start: start + page_size]
    return ApiResponse.ok(
        {
            "items": page_items,
            "total": total,
            "page": page,
            "pageSize": page_size,
            "totalPages": max(1, (total + page_size - 1) // page_size),
        }
    )


@router.get(
    "/{report_id}",
    summary="Get report by ID",
    description="Returns a single research report.",
    response_model=ApiResponse[dict],
)
async def get_report_by_id(
    report_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return a report by ID."""
    r = get_report(report_id)
    if r is None:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")
    return ApiResponse.ok(r)

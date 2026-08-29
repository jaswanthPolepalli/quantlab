"""Validations router.

Provides validation record endpoints backed by ValidationRegistry.

Endpoints
---------
GET /api/v1/validations                           – paginated list (optional filter: experiment_id)
GET /api/v1/validations/{id}                      – single validation record
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from quantlab_api.auth.dependencies import get_current_user
from quantlab_api.auth.models import CurrentUser
from quantlab_api.models.common import ApiResponse
from quantlab_api.services.backend import get_validation_registry

router = APIRouter(prefix="/validations", tags=["Validations"])


def _val_to_dict(v) -> dict:
    d = v.to_dict()
    d.setdefault("validationId", d.get("validation_id", ""))
    d.setdefault("experimentId", d.get("experiment_id", ""))
    d.setdefault("evidenceId", d.get("evidence_id", ""))
    d.setdefault("validationType", d.get("validation_type", ""))
    d.setdefault("createdAt", d.get("created_at", ""))
    return d


@router.get(
    "",
    summary="List validations",
    description=(
        "Returns a paginated list of validation records. "
        "Optionally filtered by `experiment_id`."
    ),
    response_model=ApiResponse[dict],
)
async def list_validations(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=1000)] = 20,
    experiment_id: Annotated[str | None, Query(description="Filter by experiment")] = None,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return paginated validation list from ValidationRegistry."""
    registry = get_validation_registry()
    if experiment_id:
        all_vals = registry.list_by_experiment(experiment_id)
    else:
        all_vals = registry.list()

    # Sort by created_at descending
    all_vals.sort(key=lambda v: v.created_at, reverse=True)
    total = len(all_vals)
    start = (page - 1) * page_size
    page_items = all_vals[start: start + page_size]
    return ApiResponse.ok(
        {
            "items": [_val_to_dict(v) for v in page_items],
            "total": total,
            "page": page,
            "pageSize": page_size,
            "totalPages": max(1, (total + page_size - 1) // page_size),
        }
    )


@router.get(
    "/{validation_id}",
    summary="Get validation by ID",
    description="Returns a single validation record.",
    response_model=ApiResponse[dict],
)
async def get_validation(
    validation_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return a validation record by ID."""
    registry = get_validation_registry()
    try:
        v = registry.get(validation_id)
        return ApiResponse.ok(_val_to_dict(v))
    except Exception as exc:
        name = type(exc).__name__
        if "NotFound" in name:
            raise HTTPException(status_code=404, detail=f"Validation '{validation_id}' not found.")
        raise HTTPException(status_code=500, detail=str(exc))

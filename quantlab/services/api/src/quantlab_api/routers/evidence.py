"""Evidence router.

Provides evidence record endpoints backed by the quantlab_evidence package.

Endpoints
---------
GET /api/v1/evidence                              – paginated list (optional filter: experiment_id)
GET /api/v1/evidence/{id}                         – single evidence record
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from quantlab_api.auth.dependencies import get_current_user
from quantlab_api.auth.models import CurrentUser
from quantlab_api.models.common import ApiResponse
from quantlab_api.services.backend import get_evidence_store

router = APIRouter(prefix="/evidence", tags=["Evidence"])


def _ev_to_dict(ev) -> dict:
    d = ev.to_dict()
    d.setdefault("evidenceId", d.get("evidence_id", ""))
    d.setdefault("experimentId", d.get("experiment_id", ""))
    d.setdefault("hypothesisId", d.get("hypothesis_id", ""))
    d.setdefault("createdAt", d.get("created_at", ""))
    d.setdefault("datasetVersion", d.get("dataset_version", ""))
    return d


@router.get(
    "",
    summary="List evidence",
    description=(
        "Returns a paginated list of evidence records. "
        "Optionally filtered by `experiment_id`."
    ),
    response_model=ApiResponse[dict],
)
async def list_evidence(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=1000)] = 20,
    experiment_id: Annotated[str | None, Query(description="Filter by experiment")] = None,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return paginated evidence list from the EvidenceStore."""
    store = get_evidence_store()
    all_ev = store.list(experiment_id=experiment_id)
    total = len(all_ev)
    start = (page - 1) * page_size
    end = start + page_size
    page_items = all_ev[start:end]
    return ApiResponse.ok(
        {
            "items": [_ev_to_dict(e) for e in page_items],
            "total": total,
            "page": page,
            "pageSize": page_size,
            "totalPages": max(1, (total + page_size - 1) // page_size),
        }
    )


@router.get(
    "/{evidence_id}",
    summary="Get evidence by ID",
    description="Returns a single evidence record.",
    response_model=ApiResponse[dict],
)
async def get_evidence(
    evidence_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return a single evidence record by ID."""
    store = get_evidence_store()
    try:
        ev = store.load(evidence_id)
        return ApiResponse.ok(_ev_to_dict(ev))
    except Exception as exc:
        name = type(exc).__name__
        if "NotFound" in name:
            raise HTTPException(status_code=404, detail=f"Evidence '{evidence_id}' not found.")
        raise HTTPException(status_code=500, detail=str(exc))

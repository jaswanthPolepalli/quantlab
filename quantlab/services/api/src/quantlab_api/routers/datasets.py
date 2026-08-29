"""Datasets router.

Provides dataset catalogue endpoints.
Datasets are derived from evidence records in the EvidenceStore –
each unique dataset_version found in stored evidence is exposed as a dataset entry.

Endpoints
---------
GET /api/v1/datasets          – paginated list
GET /api/v1/datasets/{id}     – single dataset
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from quantlab_api.auth.dependencies import get_current_user
from quantlab_api.auth.models import CurrentUser
from quantlab_api.models.common import ApiResponse
from quantlab_api.services.backend import get_evidence_store

router = APIRouter(prefix="/datasets", tags=["Datasets"])


def _build_dataset_catalogue() -> list[dict]:
    """Build a dataset catalogue from the evidence store."""
    store = get_evidence_store()
    all_ev = store.list()
    datasets: dict[str, dict] = {}
    for ev in all_ev:
        ds_id = ev.dataset_version
        if ds_id not in datasets:
            datasets[ds_id] = {
                "id": ds_id,
                "datasetVersion": ds_id,
                "name": ds_id,
                "featureVersions": {},
                "evidenceCount": 0,
                "experimentIds": [],
                "firstSeen": ev.created_at.isoformat(),
                "lastSeen": ev.created_at.isoformat(),
            }
        entry = datasets[ds_id]
        entry["evidenceCount"] += 1
        entry["featureVersions"].update(ev.feature_versions)
        if ev.experiment_id not in entry["experimentIds"]:
            entry["experimentIds"].append(ev.experiment_id)
        # Track latest seen
        if ev.created_at.isoformat() > entry["lastSeen"]:
            entry["lastSeen"] = ev.created_at.isoformat()
    return sorted(datasets.values(), key=lambda d: d["lastSeen"], reverse=True)


@router.get(
    "",
    summary="List datasets",
    description="Returns a paginated list of datasets derived from evidence records.",
    response_model=ApiResponse[dict],
)
async def list_datasets(
    page: Annotated[int, Query(ge=1, description="Page number")] = 1,
    page_size: Annotated[int, Query(ge=1, le=100, description="Items per page")] = 20,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return paginated dataset list."""
    catalogue = _build_dataset_catalogue()
    total = len(catalogue)
    start = (page - 1) * page_size
    page_items = catalogue[start: start + page_size]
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
    "/{dataset_id}",
    summary="Get dataset by ID",
    description="Returns a single dataset by its version identifier.",
    response_model=ApiResponse[dict],
)
async def get_dataset(
    dataset_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return a dataset by ID (dataset_version)."""
    catalogue = _build_dataset_catalogue()
    for ds in catalogue:
        if ds["id"] == dataset_id:
            return ApiResponse.ok(ds)
    raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' not found.")

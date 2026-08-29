"""Experiments router.

Provides experiment catalogue endpoints backed by the quantlab_experiments package.

Endpoints
---------
GET /api/v1/experiments             – paginated list
GET /api/v1/experiments/recent      – recent experiments (must be before /{id})
GET /api/v1/experiments/{id}        – single experiment
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from quantlab_api.auth.dependencies import get_current_user
from quantlab_api.auth.models import CurrentUser
from quantlab_api.models.common import ApiResponse
from quantlab_api.services.backend import append_activity, get_experiment_registry

router = APIRouter(prefix="/experiments", tags=["Experiments"])


def _exp_to_dict(exp) -> dict:
    d = exp.to_dict()
    # Ensure camelCase aliases expected by the frontend adapter
    d.setdefault("experimentId", d.get("experiment_id", ""))
    d.setdefault("hypothesisId", d.get("hypothesis_id", ""))
    d.setdefault("datasetVersion", d.get("dataset_version", ""))
    d.setdefault("configurationVersion", d.get("configuration_version", ""))
    d.setdefault("gitCommit", d.get("git_commit", ""))
    d.setdefault("randomSeed", d.get("random_seed", 42))
    d.setdefault("createdAt", d.get("created_at", ""))
    return d


@router.get(
    "",
    summary="List experiments",
    description="Returns a paginated list of experiments.",
    response_model=ApiResponse[dict],
)
async def list_experiments(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return paginated experiment list backed by ExperimentRegistry."""
    registry = get_experiment_registry()
    all_exps = registry.list()
    # Sort newest first (by created_at)
    all_exps.sort(key=lambda e: e.created_at, reverse=True)
    total = len(all_exps)
    start = (page - 1) * page_size
    end = start + page_size
    page_items = all_exps[start:end]
    return ApiResponse.ok(
        {
            "items": [_exp_to_dict(e) for e in page_items],
            "total": total,
            "page": page,
            "pageSize": page_size,
            "totalPages": max(1, (total + page_size - 1) // page_size),
        }
    )


@router.get(
    "/recent",
    summary="Recent experiments",
    description="Returns the N most recent experiments.",
    response_model=ApiResponse[list],
)
async def get_recent_experiments(
    limit: Annotated[int, Query(ge=1, le=50)] = 5,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return recent experiments from the ExperimentRegistry."""
    registry = get_experiment_registry()
    all_exps = registry.list()
    all_exps.sort(key=lambda e: e.created_at, reverse=True)
    recent = all_exps[:limit]
    return ApiResponse.ok([_exp_to_dict(e) for e in recent])


@router.get(
    "/{experiment_id}",
    summary="Get experiment by ID",
    description="Returns a single experiment record.",
    response_model=ApiResponse[dict],
)
async def get_experiment(
    experiment_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return a single experiment by ID."""
    registry = get_experiment_registry()
    try:
        from quantlab_experiments.exceptions import ExperimentNotFoundException
        exp = registry.get(experiment_id)
        return ApiResponse.ok(_exp_to_dict(exp))
    except Exception as exc:
        name = type(exc).__name__
        if "NotFound" in name:
            raise HTTPException(status_code=404, detail=f"Experiment '{experiment_id}' not found.")
        raise HTTPException(status_code=500, detail=str(exc))

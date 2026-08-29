"""Knowledge router.

Provides knowledge-base endpoints backed by KnowledgeEngine.

Endpoints
---------
GET /api/v1/knowledge           – paginated list
GET /api/v1/knowledge/{id}      – single knowledge entry
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from quantlab_api.auth.dependencies import get_current_user
from quantlab_api.auth.models import CurrentUser
from quantlab_api.models.common import ApiResponse
from quantlab_api.services.backend import get_knowledge_engine

router = APIRouter(prefix="/knowledge", tags=["Knowledge"])


def _ko_to_dict(ko) -> dict:
    d = ko.to_dict()
    d.setdefault("knowledgeId", d.get("knowledge_id", ""))
    d.setdefault("currentConfidence", ko.current_confidence)
    return d


@router.get(
    "",
    summary="List knowledge entries",
    description="Returns a paginated list of knowledge-base entries.",
    response_model=ApiResponse[dict],
)
async def list_knowledge(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return paginated knowledge list from KnowledgeEngine."""
    engine = get_knowledge_engine()
    all_ko = engine.all()
    total = len(all_ko)
    start = (page - 1) * page_size
    page_items = all_ko[start: start + page_size]
    return ApiResponse.ok(
        {
            "items": [_ko_to_dict(k) for k in page_items],
            "total": total,
            "page": page,
            "pageSize": page_size,
            "totalPages": max(1, (total + page_size - 1) // page_size),
        }
    )


@router.get(
    "/{knowledge_id}",
    summary="Get knowledge entry by ID",
    description="Returns a single knowledge-base entry.",
    response_model=ApiResponse[dict],
)
async def get_knowledge(
    knowledge_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return a knowledge entry by ID."""
    engine = get_knowledge_engine()
    try:
        ko = engine.get(knowledge_id)
        return ApiResponse.ok(_ko_to_dict(ko))
    except Exception as exc:
        name = type(exc).__name__
        if "NotFound" in name:
            raise HTTPException(status_code=404, detail=f"Knowledge entry '{knowledge_id}' not found.")
        raise HTTPException(status_code=500, detail=str(exc))

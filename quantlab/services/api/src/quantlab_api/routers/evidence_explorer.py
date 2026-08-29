"""Evidence Explorer router.

Rich evidence browsing, filtering, relationship graph and timeline.
Backed by quantlab_evidence.EvidenceStore and quantlab_evidence.search.

Endpoints (all under /api/v1/evidence-explorer)
---------
GET  /list                    – paginated, filtered list
GET  /batch                   – multi-id fetch (?ids=id1,id2,…)
GET  /relationships           – all evidence relationships
GET  /relationships/{id}      – relationships for a specific evidence record
GET  /graph                   – full relationship graph (nodes + edges)
GET  /timeline                – chronological timeline of events
GET  /stats                   – aggregate statistics
GET  /filter-options          – filter dropdown values
GET  /search                  – full-text search
POST /compare                 – compare a set of evidence records
GET  /{id}                    – single rich evidence record (must be last)
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Body, Depends, Query

from quantlab_api.auth.dependencies import get_current_user
from quantlab_api.auth.models import CurrentUser
from quantlab_api.models.common import ApiResponse
from quantlab_api.services.backend import get_evidence_store

router = APIRouter(prefix="/evidence-explorer", tags=["Evidence Explorer"])


def _ev_dict(ev) -> dict:
    d = ev.to_dict()
    d.setdefault("evidenceId", d.get("evidence_id", ""))
    d.setdefault("experimentId", d.get("experiment_id", ""))
    d.setdefault("hypothesisId", d.get("hypothesis_id", ""))
    d.setdefault("createdAt", d.get("created_at", ""))
    return d


# ---------------------------------------------------------------------------
# Fixed-path routes MUST be declared before the /{id} catch-all
# ---------------------------------------------------------------------------


@router.get(
    "/list",
    summary="Filtered paginated evidence list",
    description="Returns a paginated, filterable list of rich evidence records.",
    response_model=ApiResponse[dict],
)
async def list_evidence(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    sort_field: str = "updatedAt",
    sort_dir: str = "desc",
    search: str | None = None,
    confidence_min: float | None = None,
    confidence_max: float | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    types: str | None = None,
    validation_statuses: str | None = None,
    research_programs: str | None = None,
    tags: str | None = None,
    researchers: str | None = None,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return paginated evidence list with optional filtering."""
    store = get_evidence_store()

    # Build tag filter if provided
    tag_filter = None
    if tags:
        tag_filter = tags.split(",")[0].strip()  # filter by first tag for now

    all_ev = store.list(tag=tag_filter)

    # Text search
    if search:
        q_lower = search.lower()
        all_ev = [
            e for e in all_ev
            if q_lower in e.notes.lower()
            or any(q_lower in t.lower() for t in e.tags)
            or q_lower in e.experiment_id.lower()
        ]

    total = len(all_ev)
    start = (page - 1) * page_size
    page_items = all_ev[start: start + page_size]
    return ApiResponse.ok(
        {
            "items": [_ev_dict(e) for e in page_items],
            "total": total,
            "page": page,
            "pageSize": page_size,
            "totalPages": max(1, (total + page_size - 1) // page_size),
        }
    )


@router.get(
    "/batch",
    summary="Batch fetch evidence records",
    description="Fetch multiple evidence records by comma-separated IDs.",
    response_model=ApiResponse[list],
)
async def batch_get_evidence(
    ids: Annotated[str, Query(description="Comma-separated evidence IDs")],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Batch-fetch evidence records from the store."""
    store = get_evidence_store()
    id_list = [i.strip() for i in ids.split(",") if i.strip()]
    results = []
    for eid in id_list:
        try:
            ev = store.load(eid)
            results.append(_ev_dict(ev))
        except Exception:  # noqa: BLE001
            pass  # skip missing IDs silently
    return ApiResponse.ok(results)


@router.get(
    "/relationships",
    summary="All evidence relationships",
    description="Returns every relationship link in the evidence graph.",
    response_model=ApiResponse[list],
)
async def get_all_relationships(
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return all evidence relationship edges from the store."""
    store = get_evidence_store()
    all_ev = store.list()
    rels: list[dict] = []
    for ev in all_ev:
        for rel in ev.relationships:
            rels.append(
                {
                    "sourceId": ev.evidence_id,
                    "targetId": rel.target_id,
                    "type": rel.relationship_type.value if hasattr(rel.relationship_type, "value") else str(rel.relationship_type),
                    "description": getattr(rel, "description", ""),
                }
            )
    return ApiResponse.ok(rels)


@router.get(
    "/relationships/{evidence_id}",
    summary="Evidence relationships by record ID",
    description="Returns relationship links for a specific evidence record.",
    response_model=ApiResponse[list],
)
async def get_relationships(
    evidence_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return relationships for one evidence record."""
    store = get_evidence_store()
    try:
        ev = store.load(evidence_id)
    except Exception:  # noqa: BLE001
        return ApiResponse.ok([])
    rels = [
        {
            "sourceId": ev.evidence_id,
            "targetId": rel.target_id,
            "type": rel.relationship_type.value if hasattr(rel.relationship_type, "value") else str(rel.relationship_type),
            "description": getattr(rel, "description", ""),
        }
        for rel in ev.relationships
    ]
    return ApiResponse.ok(rels)


@router.get(
    "/graph",
    summary="Evidence relationship graph",
    description="Returns nodes and edges for the full evidence relationship graph.",
    response_model=ApiResponse[dict],
)
async def get_graph(
    focus: str | None = None,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return evidence relationship graph as nodes + edges."""
    store = get_evidence_store()
    all_ev = store.list()
    nodes = [
        {
            "id": ev.evidence_id,
            "label": ev.experiment_id,
            "type": "evidence",
            "metrics": dict(ev.metrics),
            "tags": list(ev.tags),
        }
        for ev in all_ev
    ]
    edges = []
    for ev in all_ev:
        for rel in ev.relationships:
            edges.append(
                {
                    "source": ev.evidence_id,
                    "target": rel.target_id,
                    "type": rel.relationship_type.value if hasattr(rel.relationship_type, "value") else str(rel.relationship_type),
                }
            )
    return ApiResponse.ok({"nodes": nodes, "edges": edges})


@router.get(
    "/timeline",
    summary="Evidence timeline",
    description="Returns a chronological timeline of evidence events.",
    response_model=ApiResponse[list],
)
async def get_timeline(
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return evidence sorted chronologically as timeline events."""
    store = get_evidence_store()
    all_ev = store.list()
    all_ev.sort(key=lambda e: e.created_at)
    timeline = [
        {
            "id": ev.evidence_id,
            "timestamp": ev.created_at.isoformat(),
            "experimentId": ev.experiment_id,
            "hypothesisId": ev.hypothesis_id,
            "tags": list(ev.tags),
            "version": ev.version,
        }
        for ev in all_ev
    ]
    return ApiResponse.ok(timeline)


@router.get(
    "/stats",
    summary="Evidence statistics",
    description="Returns aggregate statistics for the evidence explorer.",
    response_model=ApiResponse[dict],
)
async def get_stats(
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return evidence statistics from store summary."""
    store = get_evidence_store()
    summary = store.summary()
    total = store.count()
    all_ev = store.list()
    # Collect unique experiments, hypotheses, and all tags
    exp_ids = {e.experiment_id for e in all_ev}
    hyp_ids = {e.hypothesis_id for e in all_ev}
    all_tags: list[str] = []
    for e in all_ev:
        all_tags.extend(e.tags)
    tag_counts: dict[str, int] = {}
    for t in all_tags:
        tag_counts[t] = tag_counts.get(t, 0) + 1

    return ApiResponse.ok(
        {
            "totalEvidence": total,
            "uniqueExperiments": len(exp_ids),
            "uniqueHypotheses": len(hyp_ids),
            "topTags": sorted(tag_counts.items(), key=lambda x: -x[1])[:10],
        }
    )


@router.get(
    "/filter-options",
    summary="Filter options",
    description="Returns dropdown data for evidence explorer filters.",
    response_model=ApiResponse[dict],
)
async def get_filter_options(
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return available filter option values derived from stored evidence."""
    store = get_evidence_store()
    all_ev = store.list()
    tags: set[str] = set()
    experiment_ids: set[str] = set()
    hypothesis_ids: set[str] = set()
    for ev in all_ev:
        tags.update(ev.tags)
        experiment_ids.add(ev.experiment_id)
        hypothesis_ids.add(ev.hypothesis_id)
    return ApiResponse.ok(
        {
            "tags": sorted(tags),
            "experimentIds": sorted(experiment_ids),
            "hypothesisIds": sorted(hypothesis_ids),
        }
    )


@router.get(
    "/search",
    summary="Search evidence",
    description="Full-text search over evidence records.",
    response_model=ApiResponse[list],
)
async def search_evidence(
    q: Annotated[str, Query(description="Search query string")],
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Search evidence records via EvidenceSearchEngine."""
    store = get_evidence_store()
    from quantlab_evidence.query import EvidenceQuery
    query = EvidenceQuery()
    results = store.search(query, text=q)
    return ApiResponse.ok([_ev_dict(e) for e in results[:limit]])


@router.post(
    "/compare",
    summary="Compare evidence records",
    description="Compare two or more evidence records side-by-side.",
    response_model=ApiResponse[list],
)
async def compare_evidence(
    body: Annotated[dict, Body(description='{"ids": ["id1", "id2", ...]}')] = {},
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Compare evidence records side-by-side."""
    store = get_evidence_store()
    ids = body.get("ids", [])
    results = []
    for eid in ids:
        try:
            ev = store.load(str(eid))
            results.append(_ev_dict(ev))
        except Exception:  # noqa: BLE001
            pass
    return ApiResponse.ok(results)


# ---------------------------------------------------------------------------
# Wildcard / ID route – MUST come last
# ---------------------------------------------------------------------------


@router.get(
    "/{evidence_id}",
    summary="Get rich evidence record",
    description="Returns a single rich evidence record with full metadata.",
    response_model=ApiResponse[dict],
)
async def get_evidence_by_id(
    evidence_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return a rich evidence record by ID."""
    from fastapi import HTTPException
    store = get_evidence_store()
    try:
        ev = store.load(evidence_id)
        return ApiResponse.ok(_ev_dict(ev))
    except Exception as exc:
        name = type(exc).__name__
        if "NotFound" in name:
            raise HTTPException(status_code=404, detail=f"Evidence '{evidence_id}' not found.")
        raise HTTPException(status_code=500, detail=str(exc))

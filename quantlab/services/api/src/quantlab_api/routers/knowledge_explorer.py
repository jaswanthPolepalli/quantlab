"""Knowledge Explorer router.

Rich knowledge browsing with graph, contradictions, and chart data.
Backed by quantlab_knowledge.KnowledgeEngine.

Endpoints (all under /api/v1/knowledge-explorer)
---------
GET  /knowledge                       – filtered paginated list
GET  /knowledge/tags                  – available tags
GET  /knowledge/stats                 – summary statistics
GET  /knowledge/{id}                  – detail with related entities
GET  /hypotheses                      – hypothesis list
GET  /hypotheses/by-knowledge/{id}    – hypotheses linked to a knowledge entry
GET  /hypotheses/{id}                 – single hypothesis
GET  /programs                        – research program list
GET  /programs/{id}                   – single program
GET  /graph                           – full knowledge graph
GET  /graph/neighbors/{nodeId}        – graph neighbours
GET  /contradictions                  – contradiction list
GET  /contradictions/{id}             – single contradiction
GET  /charts/confidence-trends        – confidence trend data
GET  /charts/knowledge-growth         – growth chart data
GET  /charts/evidence-contribution    – evidence contribution pie
GET  /charts/validation-outcomes      – validation outcome pie
GET  /charts/program-confidence       – program confidence bar
GET  /saved-views                     – saved filter views
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from quantlab_api.auth.dependencies import get_current_user
from quantlab_api.auth.models import CurrentUser
from quantlab_api.models.common import ApiResponse
from quantlab_api.services.backend import get_knowledge_engine, get_hypothesis_registry

router = APIRouter(prefix="/knowledge-explorer", tags=["Knowledge Explorer"])


def _ko_dict(ko) -> dict:
    d = ko.to_dict()
    d.setdefault("knowledgeId", d.get("knowledge_id", ""))
    d.setdefault("currentConfidence", ko.current_confidence)
    return d


# ── Knowledge ────────────────────────────────────────────────────────────────

@router.get("/knowledge/tags", summary="Knowledge tags", response_model=ApiResponse[list])
async def get_all_tags(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[list]:
    """Return all knowledge entity tags."""
    engine = get_knowledge_engine()
    all_ko = engine.all()
    tags: set[str] = set()
    for ko in all_ko:
        tags.update(ko.tags)
    return ApiResponse.ok(sorted(tags))


@router.get("/knowledge/stats", summary="Knowledge statistics", response_model=ApiResponse[dict])
async def get_summary_stats(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[dict]:
    """Return summary statistics for the knowledge base."""
    engine = get_knowledge_engine()
    summary = engine.summary()
    return ApiResponse.ok(
        {
            "totalObjects": summary.total_knowledge_objects,
            "averageConfidence": round(summary.average_confidence, 4),
            "totalRelationships": summary.total_relationships,
            "totalTimelineEvents": summary.total_timeline_events,
            "knowledgeWithContradictions": summary.knowledge_with_contradictions,
            "knowledgeWithRecommendations": summary.knowledge_with_recommendations,
            "topTopics": list(summary.top_topics),
        }
    )


@router.get("/knowledge", summary="List knowledge", response_model=ApiResponse[dict])
async def list_knowledge(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    query: str | None = None,
    status: str | None = None,
    research_program_id: str | None = None,
    confidence_min: float | None = None,
    confidence_max: float | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    sort_by: str | None = None,
    sort_order: str | None = None,
    tags: str | None = None,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return filtered, paginated knowledge list."""
    engine = get_knowledge_engine()

    if query:
        from quantlab_knowledge.search import SearchQuery
        sq = SearchQuery(text=query)
        all_ko = engine.search(sq)
    else:
        all_ko = engine.all()

    # Filter by confidence range
    if confidence_min is not None:
        all_ko = [k for k in all_ko if k.current_confidence >= confidence_min]
    if confidence_max is not None:
        all_ko = [k for k in all_ko if k.current_confidence <= confidence_max]

    # Filter by tags (comma-separated)
    if tags:
        tag_set = {t.strip() for t in tags.split(",") if t.strip()}
        all_ko = [k for k in all_ko if tag_set.intersection(set(k.tags))]

    total = len(all_ko)
    start = (page - 1) * page_size
    page_items = all_ko[start: start + page_size]
    return ApiResponse.ok(
        {
            "items": [_ko_dict(k) for k in page_items],
            "total": total,
            "page": page,
            "pageSize": page_size,
            "totalPages": max(1, (total + page_size - 1) // page_size),
        }
    )


@router.get("/knowledge/{knowledge_id}", summary="Get knowledge detail", response_model=ApiResponse[dict])
async def get_knowledge_by_id(
    knowledge_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return a knowledge entity with full detail."""
    engine = get_knowledge_engine()
    try:
        ko = engine.get(knowledge_id)
        d = _ko_dict(ko)
        # Attach timeline events for this object
        timeline_events = [
            {
                "knowledgeId": ev.knowledge_id,
                "phase": ev.phase.value if hasattr(ev.phase, "value") else str(ev.phase),
                "description": ev.description,
                "timestamp": ev.timestamp.isoformat(),
                "artifactId": ev.artifact_id,
            }
            for ev in engine.timeline
            if ev.knowledge_id == knowledge_id
        ]
        d["timelineEvents"] = timeline_events
        # Attach recommendations
        d.setdefault("recommendations", [r if isinstance(r, str) else str(r) for r in ko.recommendations])
        return ApiResponse.ok(d)
    except Exception as exc:
        name = type(exc).__name__
        if "NotFound" in name:
            raise HTTPException(status_code=404, detail=f"Knowledge '{knowledge_id}' not found.")
        raise HTTPException(status_code=500, detail=str(exc))


# ── Hypotheses ───────────────────────────────────────────────────────────────

@router.get(
    "/hypotheses/by-knowledge/{knowledge_id}",
    summary="Hypotheses by knowledge entry",
    response_model=ApiResponse[list],
)
async def get_hypotheses_by_knowledge(
    knowledge_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return hypotheses linked to a knowledge entry."""
    engine = get_knowledge_engine()
    hyp_store = get_hypothesis_registry()
    try:
        ko = engine.get(knowledge_id)
    except Exception:  # noqa: BLE001
        return ApiResponse.ok([])

    hyps = []
    for hid in ko.hypothesis_ids:
        hyp = hyp_store.get(hid)
        if hyp:
            hyps.append(hyp.to_dict())
    return ApiResponse.ok(hyps)


@router.get("/hypotheses", summary="List hypotheses", response_model=ApiResponse[dict])
async def list_hypotheses(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    query: str | None = None,
    status: str | None = None,
    research_program_id: str | None = None,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return paginated hypothesis list from in-memory store."""
    hyp_store = get_hypothesis_registry()
    all_hyps = list(hyp_store.values())
    if query:
        q_lower = query.lower()
        all_hyps = [h for h in all_hyps if q_lower in h.title.lower() or q_lower in h.description.lower()]
    total = len(all_hyps)
    start = (page - 1) * page_size
    page_items = all_hyps[start: start + page_size]
    return ApiResponse.ok(
        {
            "items": [h.to_dict() for h in page_items],
            "total": total,
            "page": page,
            "pageSize": page_size,
            "totalPages": max(1, (total + page_size - 1) // page_size),
        }
    )


@router.get("/hypotheses/{hypothesis_id}", summary="Get hypothesis", response_model=ApiResponse[dict])
async def get_hypothesis_by_id(
    hypothesis_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return a single hypothesis."""
    hyp_store = get_hypothesis_registry()
    hyp = hyp_store.get(hypothesis_id)
    if hyp is None:
        raise HTTPException(status_code=404, detail=f"Hypothesis '{hypothesis_id}' not found.")
    return ApiResponse.ok(hyp.to_dict())


# ── Programs ─────────────────────────────────────────────────────────────────

@router.get("/programs", summary="List research programs", response_model=ApiResponse[list])
async def list_programs(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[list]:
    """Return all research programs (derived from knowledge tags)."""
    engine = get_knowledge_engine()
    all_ko = engine.all()
    programs: dict[str, dict] = {}
    for ko in all_ko:
        for tag in ko.tags:
            if tag.startswith("RP-") or tag.startswith("program:"):
                prog_id = tag
                if prog_id not in programs:
                    programs[prog_id] = {
                        "id": prog_id,
                        "name": prog_id,
                        "knowledgeCount": 0,
                    }
                programs[prog_id]["knowledgeCount"] += 1
    return ApiResponse.ok(list(programs.values()))


@router.get("/programs/{program_id}", summary="Get program", response_model=ApiResponse[dict])
async def get_program_by_id(
    program_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return a single research program."""
    engine = get_knowledge_engine()
    all_ko = engine.all()
    related = [_ko_dict(k) for k in all_ko if program_id in k.tags]
    if not related:
        raise HTTPException(status_code=404, detail=f"Program '{program_id}' not found.")
    return ApiResponse.ok(
        {
            "id": program_id,
            "name": program_id,
            "knowledgeEntries": related,
        }
    )


# ── Graph ─────────────────────────────────────────────────────────────────────

@router.get("/graph/neighbors/{node_id}", summary="Graph neighbours", response_model=ApiResponse[dict])
async def get_graph_neighbors(
    node_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return graph neighbours for a node."""
    engine = get_knowledge_engine()
    graph = engine.graph
    try:
        neighbors = graph.neighbours(node_id)
        edges = graph.relationships_from(node_id)
        return ApiResponse.ok(
            {
                "nodeId": node_id,
                "neighbors": list(neighbors),
                "edges": [
                    {
                        "source": e.source_id,
                        "target": e.target_id,
                        "type": e.relationship_type.value if hasattr(e.relationship_type, "value") else str(e.relationship_type),
                    }
                    for e in edges
                ],
            }
        )
    except Exception:  # noqa: BLE001
        return ApiResponse.ok({"nodeId": node_id, "neighbors": [], "edges": []})


@router.get("/graph", summary="Knowledge graph", response_model=ApiResponse[dict])
async def get_graph(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[dict]:
    """Return the full knowledge graph."""
    engine = get_knowledge_engine()
    graph = engine.graph
    all_ko = engine.all()
    nodes = [
        {
            "id": ko.knowledge_id,
            "label": ko.topic,
            "confidence": ko.current_confidence,
            "tags": list(ko.tags),
        }
        for ko in all_ko
    ]
    edges = [
        {
            "source": rel.source_id,
            "target": rel.target_id,
            "type": rel.relationship_type.value if hasattr(rel.relationship_type, "value") else str(rel.relationship_type),
        }
        for rel in graph.all_relationships()
    ]
    return ApiResponse.ok({"nodes": nodes, "edges": edges})


# ── Contradictions ────────────────────────────────────────────────────────────

@router.get("/contradictions", summary="List contradictions", response_model=ApiResponse[list])
async def list_contradictions(
    severity: str | None = None,
    type: str | None = None,
    status: str | None = None,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return all knowledge objects with contradicting evidence."""
    engine = get_knowledge_engine()
    all_ko = engine.all()
    contradictions = []
    for ko in all_ko:
        if ko.contradicting_evidence:
            contradictions.append(
                {
                    "id": ko.knowledge_id,
                    "topic": ko.topic,
                    "supportingCount": len(ko.supporting_evidence),
                    "contradictingCount": len(ko.contradicting_evidence),
                    "confidence": ko.current_confidence,
                    "severity": "high" if len(ko.contradicting_evidence) > len(ko.supporting_evidence) else "low",
                    "status": "open",
                }
            )
    return ApiResponse.ok(contradictions)


@router.get("/contradictions/{contradiction_id}", summary="Get contradiction", response_model=ApiResponse[dict])
async def get_contradiction_by_id(
    contradiction_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return a single contradiction record."""
    engine = get_knowledge_engine()
    try:
        ko = engine.get(contradiction_id)
        return ApiResponse.ok(
            {
                "id": ko.knowledge_id,
                "topic": ko.topic,
                "supportingEvidence": list(ko.supporting_evidence),
                "contradictingEvidence": list(ko.contradicting_evidence),
                "confidence": ko.current_confidence,
                "severity": "high" if len(ko.contradicting_evidence) > len(ko.supporting_evidence) else "low",
            }
        )
    except Exception:  # noqa: BLE001
        raise HTTPException(status_code=404, detail=f"Contradiction '{contradiction_id}' not found.")


# ── Charts ────────────────────────────────────────────────────────────────────

@router.get("/charts/confidence-trends", summary="Confidence trends", response_model=ApiResponse[list])
async def get_confidence_trends(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[list]:
    """Return confidence trend chart data from knowledge confidence histories."""
    engine = get_knowledge_engine()
    all_ko = engine.all()
    series = []
    for ko in all_ko:
        history = ko.confidence_history
        if history.entries:
            series.append(
                {
                    "knowledgeId": ko.knowledge_id,
                    "topic": ko.topic,
                    "dataPoints": [
                        {
                            "timestamp": e.timestamp.isoformat(),
                            "confidence": e.value,
                            "reason": e.reason,
                        }
                        for e in history.entries
                    ],
                }
            )
    return ApiResponse.ok(series)


@router.get("/charts/knowledge-growth", summary="Knowledge growth", response_model=ApiResponse[list])
async def get_knowledge_growth(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[list]:
    """Return knowledge growth chart data from timeline.

    Returns an empty list when the knowledge store has no timeline events
    rather than raising an unhandled exception (DEF-003).
    """
    engine = get_knowledge_engine()

    # Guard: timeline may be empty or raise on an uninitialised store
    try:
        events = list(engine.timeline)
    except Exception:  # noqa: BLE001
        events = []

    # Group by month
    monthly: dict[str, int] = {}
    for ev in events:
        try:
            month = ev.timestamp.strftime("%Y-%m")
            monthly[month] = monthly.get(month, 0) + 1
        except Exception:  # noqa: BLE001
            continue

    series = [{"month": k, "count": v} for k, v in sorted(monthly.items())]
    return ApiResponse.ok(series)


@router.get("/charts/evidence-contribution", summary="Evidence contribution", response_model=ApiResponse[list])
async def get_evidence_contribution(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[list]:
    """Return evidence contribution chart data."""
    engine = get_knowledge_engine()
    all_ko = engine.all()
    supporting = sum(len(ko.supporting_evidence) for ko in all_ko)
    contradicting = sum(len(ko.contradicting_evidence) for ko in all_ko)
    return ApiResponse.ok(
        [
            {"name": "Supporting", "value": supporting, "color": "#22c55e"},
            {"name": "Contradicting", "value": contradicting, "color": "#ef4444"},
        ]
    )


@router.get("/charts/validation-outcomes", summary="Validation outcomes", response_model=ApiResponse[list])
async def get_validation_outcomes(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[list]:
    """Return validation outcome chart data from validation registry."""
    from quantlab_api.services.backend import get_validation_registry
    from quantlab_validation.validation_status import ValidationStatus
    registry = get_validation_registry()
    all_vals = registry.list()
    counts: dict[str, int] = {}
    for v in all_vals:
        key = v.status.value
        counts[key] = counts.get(key, 0) + 1
    colours = {
        ValidationStatus.PASSED.value: "#22c55e",
        ValidationStatus.FAILED.value: "#ef4444",
        ValidationStatus.WARNING.value: "#f59e0b",
        ValidationStatus.RUNNING.value: "#3b82f6",
        ValidationStatus.QUEUED.value: "#8b5cf6",
        ValidationStatus.CREATED.value: "#94a3b8",
    }
    return ApiResponse.ok(
        [
            {"name": k, "value": v, "color": colours.get(k, "#94a3b8")}
            for k, v in counts.items()
        ]
    )


@router.get("/charts/program-confidence", summary="Program confidence", response_model=ApiResponse[list])
async def get_program_confidence(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[list]:
    """Return program confidence bar chart data."""
    engine = get_knowledge_engine()
    all_ko = engine.all()
    # Group confidence by program tag
    program_conf: dict[str, list[float]] = {}
    for ko in all_ko:
        for tag in ko.tags:
            if tag.startswith("RP-") or tag.startswith("program:"):
                program_conf.setdefault(tag, []).append(ko.current_confidence)
    result = [
        {
            "program": prog,
            "averageConfidence": sum(confs) / len(confs),
            "count": len(confs),
        }
        for prog, confs in program_conf.items()
    ]
    return ApiResponse.ok(result)


# ── Saved Views ───────────────────────────────────────────────────────────────

@router.get("/saved-views", summary="Saved views", response_model=ApiResponse[list])
async def list_saved_views(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[list]:
    """Return saved filter views (empty list – views are user-local)."""
    return ApiResponse.ok([])

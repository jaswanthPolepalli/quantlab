"""Dashboard router.

Provides aggregate statistics and chart-ready data for the Studio dashboard.
All data is derived from the real backend packages.

Endpoints
---------
GET /api/v1/dashboard/stats
GET /api/v1/dashboard/research-progress
GET /api/v1/dashboard/validation-status
GET /api/v1/dashboard/evidence-summary
GET /api/v1/dashboard/knowledge-growth
"""

from __future__ import annotations

from collections import defaultdict

from fastapi import APIRouter, Depends

from quantlab_api.auth.dependencies import get_current_user
from quantlab_api.auth.models import CurrentUser
from quantlab_api.models.common import ApiResponse
from quantlab_api.services.backend import (
    get_evidence_store,
    get_experiment_registry,
    get_knowledge_engine,
    get_validation_registry,
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get(
    "/stats",
    summary="Dashboard statistics",
    description="Returns aggregate counters for the Studio dashboard header.",
    response_model=ApiResponse[dict],
)
async def get_stats(
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return live dashboard summary statistics from backend packages."""
    exp_registry = get_experiment_registry()
    ev_store = get_evidence_store()
    val_registry = get_validation_registry()
    ke = get_knowledge_engine()

    all_exps = exp_registry.list()
    from quantlab_experiments.status import ExperimentStatus
    active = sum(1 for e in all_exps if e.status in (ExperimentStatus.RUNNING, ExperimentStatus.QUEUED))
    completed = sum(1 for e in all_exps if e.status == ExperimentStatus.COMPLETED)
    total_exps = len(all_exps)

    from quantlab_validation.validation_status import ValidationStatus
    all_vals = val_registry.list()
    pending_validations = sum(1 for v in all_vals if v.status in (ValidationStatus.CREATED, ValidationStatus.QUEUED, ValidationStatus.RUNNING))

    total_evidence = ev_store.count()
    knowledge_entries = len(ke.all())

    # Experiments this week
    from datetime import UTC, datetime, timedelta
    week_ago = datetime.now(UTC) - timedelta(days=7)
    exps_this_week = sum(1 for e in all_exps if e.created_at >= week_ago)

    # Success rate (completed / total non-zero)
    if total_exps > 0:
        success_rate = round(completed / total_exps * 100, 1)
    else:
        success_rate = 0.0

    return ApiResponse.ok(
        {
            "activeExperiments": active,
            "pendingValidations": pending_validations,
            "totalEvidence": total_evidence,
            "knowledgeEntries": knowledge_entries,
            "experimentsThisWeek": exps_this_week,
            "successRate": success_rate,
            "totalExperiments": total_exps,
            "completedExperiments": completed,
        }
    )


@router.get(
    "/research-progress",
    summary="Research progress over time",
    description="Returns monthly experiment / evidence / validation counts.",
    response_model=ApiResponse[list],
)
async def get_research_progress(
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return monthly research-progress series from real data."""
    exp_registry = get_experiment_registry()
    ev_store = get_evidence_store()
    val_registry = get_validation_registry()

    monthly: dict[str, dict[str, int]] = defaultdict(lambda: {"experiments": 0, "evidence": 0, "validations": 0})

    for exp in exp_registry.list():
        month = exp.created_at.strftime("%Y-%m")
        monthly[month]["experiments"] += 1

    for ev in ev_store.list():
        month = ev.created_at.strftime("%Y-%m")
        monthly[month]["evidence"] += 1

    for val in val_registry.list():
        month = val.created_at.strftime("%Y-%m")
        monthly[month]["validations"] += 1

    series = [
        {"month": month, **counts}
        for month, counts in sorted(monthly.items())
    ]
    return ApiResponse.ok(series)


@router.get(
    "/validation-status",
    summary="Validation status distribution",
    description="Returns pie-chart data for validation outcomes.",
    response_model=ApiResponse[list],
)
async def get_validation_status(
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return live validation status distribution."""
    val_registry = get_validation_registry()
    from quantlab_validation.validation_status import ValidationStatus

    status_counts: dict[str, int] = {s.value: 0 for s in ValidationStatus}
    for val in val_registry.list():
        key = val.status.value
        status_counts[key] = status_counts.get(key, 0) + 1

    colour_map = {
        ValidationStatus.PASSED.value: "#22c55e",
        ValidationStatus.FAILED.value: "#ef4444",
        ValidationStatus.CREATED.value: "#f59e0b",
        ValidationStatus.QUEUED.value: "#f59e0b",
        ValidationStatus.RUNNING.value: "#3b82f6",
        ValidationStatus.WARNING.value: "#8b5cf6",
    }

    return ApiResponse.ok(
        [
            {
                "name": status.replace("_", " ").title(),
                "value": count,
                "color": colour_map.get(status, "#94a3b8"),
            }
            for status, count in status_counts.items()
            if count > 0
        ]
        or [
            # Default distribution shape when no data yet
            {"name": "Passed", "value": 0, "color": "#22c55e"},
            {"name": "Failed", "value": 0, "color": "#ef4444"},
            {"name": "Pending", "value": 0, "color": "#f59e0b"},
            {"name": "In Review", "value": 0, "color": "#3b82f6"},
            {"name": "Conditional", "value": 0, "color": "#8b5cf6"},
        ]
    )


@router.get(
    "/evidence-summary",
    summary="Evidence type summary by month",
    description="Returns monthly evidence counts split by type.",
    response_model=ApiResponse[list],
)
async def get_evidence_summary(
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return monthly evidence type distribution from the evidence store."""
    ev_store = get_evidence_store()
    all_ev = ev_store.list()

    monthly: dict[str, dict[str, int]] = defaultdict(lambda: {"quantitative": 0, "qualitative": 0, "other": 0})

    for ev in all_ev:
        month = ev.created_at.strftime("%Y-%m")
        # Classify by tags
        tags = {t.lower() for t in ev.tags}
        if "qualitative" in tags:
            monthly[month]["qualitative"] += 1
        elif ev.metrics:
            monthly[month]["quantitative"] += 1
        else:
            monthly[month]["other"] += 1

    series = [{"month": month, **counts} for month, counts in sorted(monthly.items())]
    return ApiResponse.ok(series)


@router.get(
    "/knowledge-growth",
    summary="Knowledge growth over time",
    description="Returns monthly knowledge-base growth by confidence tier.",
    response_model=ApiResponse[dict],
)
async def get_knowledge_growth(
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return monthly knowledge growth from the KnowledgeEngine timeline.

    Returns an empty series and zero-snapshot when the knowledge store is
    empty rather than raising an unhandled exception (DEF-003).
    """
    ke = get_knowledge_engine()

    # Guard: timeline may be empty or raise on an uninitialised store
    try:
        events = list(ke.timeline)
    except Exception:  # noqa: BLE001
        events = []

    monthly: dict[str, int] = defaultdict(int)
    for ev in events:
        try:
            month = ev.timestamp.strftime("%Y-%m")
            monthly[month] += 1
        except Exception:  # noqa: BLE001
            continue

    # Guard: ke.all() may raise on an uninitialised store
    try:
        all_ko = ke.all()
    except Exception:  # noqa: BLE001
        all_ko = []

    high = sum(1 for k in all_ko if k.current_confidence >= 0.7)
    medium = sum(1 for k in all_ko if 0.4 <= k.current_confidence < 0.7)
    low = sum(1 for k in all_ko if k.current_confidence < 0.4)

    series = [
        {"month": month, "events": count}
        for month, count in sorted(monthly.items())
    ]

    # Append current snapshot as metadata
    return ApiResponse.ok(
        {
            "series": series,
            "snapshot": {
                "highConfidence": high,
                "mediumConfidence": medium,
                "lowConfidence": low,
                "total": len(all_ko),
            },
        }
    )

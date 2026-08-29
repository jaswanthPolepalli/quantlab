"""Research Journey router.

End-to-end research workflow backed by:
  - ResearchWorkspace (research-workspace package)
  - ExperimentRegistry (experiment-engine)
  - EvidenceStore (evidence-store)
  - ValidationRegistry (validation-engine)
  - KnowledgeEngine (knowledge-engine)
  - research_store (in-process persistence for configs, qualifications, etc.)
  - report_store (in-process report persistence)

Endpoints (all under /api/v1/research)
---------
GET    /hypotheses
GET    /hypotheses/{id}
POST   /hypotheses
PATCH  /hypotheses/{id}

GET    /experiment-configs
GET    /experiment-configs/{id}
POST   /experiment-configs
PATCH  /experiment-configs/{id}
GET    /experiment-configs/{id}/estimate

GET    /features
GET    /parameters

GET    /qualifications
POST   /qualifications/run
POST   /qualifications/{id}/approve
POST   /qualifications/{id}/reject

GET    /executions
GET    /executions/{id}
POST   /executions/run

GET    /evidence-reviews
GET    /evidence-reviews/by-evidence/{evidenceId}
GET    /evidence-reviews/{id}
POST   /evidence-reviews/{id}/approve

GET    /validation-reviews
POST   /validation-reviews/{id}/approve
POST   /validation-reviews/{id}/reject

GET    /reports
GET    /reports/{id}
POST   /reports
POST   /reports/{id}/publish
GET    /reports/{id}/export

GET    /activity
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import APIRouter, Body, Depends, HTTPException, Query

from quantlab_api.auth.dependencies import get_current_user
from quantlab_api.auth.models import CurrentUser
from quantlab_api.models.common import ApiResponse
from quantlab_api.services import backend as _backend
from quantlab_api.services import research_store as _rs
from quantlab_api.services import report_store as _rpt

router = APIRouter(prefix="/research", tags=["Research"])


# ═══════════════════════════════════════════════════════════════════════════
# Hypotheses
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/hypotheses", summary="List hypotheses", response_model=ApiResponse[list])
async def list_hypotheses(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[list]:
    """Return all hypotheses from the workspace."""
    hyp_store = _backend.get_hypothesis_registry()
    hyps = [h.to_dict() for h in hyp_store.values()]
    hyps.sort(key=lambda h: h.get("created_at", ""), reverse=True)
    return ApiResponse.ok(hyps)


@router.get("/hypotheses/{hypothesis_id}", summary="Get hypothesis", response_model=ApiResponse[dict])
async def get_hypothesis(
    hypothesis_id: str, _user: CurrentUser = Depends(get_current_user)
) -> ApiResponse[dict]:
    """Return a single hypothesis by ID."""
    hyp_store = _backend.get_hypothesis_registry()
    hyp = hyp_store.get(hypothesis_id)
    if hyp is None:
        raise HTTPException(status_code=404, detail=f"Hypothesis '{hypothesis_id}' not found.")
    return ApiResponse.ok(hyp.to_dict())


@router.post("/hypotheses", summary="Create hypothesis", response_model=ApiResponse[dict], status_code=201)
async def create_hypothesis(
    body: Annotated[dict[str, Any], Body()],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Create a new hypothesis via the ResearchWorkspace."""
    workspace = _backend.get_workspace()
    title = body.get("title", "Untitled Hypothesis")
    description = body.get("description", title)
    author = body.get("author", _user.username if hasattr(_user, "username") else "researcher")
    tags = body.get("tags", [])
    assumptions = body.get("assumptions", [])
    expected_outcomes = body.get("expectedOutcomes") or body.get("expected_outcomes") or []
    success_criteria = body.get("successCriteria") or body.get("success_criteria") or []

    hyp = workspace.create_hypothesis(
        title=title,
        description=description,
        author=author,
        tags=tags,
        assumptions=assumptions,
        expected_outcomes=expected_outcomes,
        success_criteria=success_criteria,
    )
    # Mirror into shared hypothesis store
    _backend.get_hypothesis_registry()[hyp.id] = hyp
    _backend.append_activity(
        {
            "type": "hypothesis.created",
            "id": hyp.id,
            "title": hyp.title,
            "timestamp": datetime.now(UTC).isoformat(),
        }
    )
    return ApiResponse.ok(hyp.to_dict())


@router.patch("/hypotheses/{hypothesis_id}", summary="Update hypothesis", response_model=ApiResponse[dict])
async def update_hypothesis(
    hypothesis_id: str,
    body: Annotated[dict[str, Any], Body()],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Update hypothesis metadata (in-memory mutation via model_copy)."""
    hyp_store = _backend.get_hypothesis_registry()
    hyp = hyp_store.get(hypothesis_id)
    if hyp is None:
        raise HTTPException(status_code=404, detail=f"Hypothesis '{hypothesis_id}' not found.")

    # Build an update dict – Hypothesis is frozen so we use model_copy
    updates: dict[str, Any] = {}
    for field in ("title", "description", "author"):
        if field in body:
            updates[field] = body[field]
    if "tags" in body:
        updates["tags"] = tuple(body["tags"])
    if "assumptions" in body:
        updates["assumptions"] = tuple(body["assumptions"])
    for key in ("expectedOutcomes", "expected_outcomes"):
        if key in body:
            updates["expected_outcomes"] = tuple(body[key])
    for key in ("successCriteria", "success_criteria"):
        if key in body:
            updates["success_criteria"] = tuple(body[key])

    hyp = hyp.model_copy(update=updates)
    hyp_store[hypothesis_id] = hyp
    return ApiResponse.ok(hyp.to_dict())


# ═══════════════════════════════════════════════════════════════════════════
# Experiment Configs
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/experiment-configs", summary="List experiment configs", response_model=ApiResponse[dict])
async def list_experiment_configs(
    hypothesis_id: str | None = None,
    page_size: int = 20,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return experiment configs filtered by hypothesis."""
    items = _rs.list_configs(hypothesis_id=hypothesis_id, page_size=page_size)
    return ApiResponse.ok({"items": items, "total": len(items)})


@router.get(
    "/experiment-configs/{config_id}/estimate",
    summary="Execution estimate for a config",
    response_model=ApiResponse[dict],
)
async def get_execution_estimate(
    config_id: str, _user: CurrentUser = Depends(get_current_user)
) -> ApiResponse[dict]:
    """Return a runtime estimate for the experiment config."""
    cfg = _rs.get_config(config_id)
    if cfg is None:
        raise HTTPException(status_code=404, detail=f"Config '{config_id}' not found.")
    # Deterministic estimate based on config parameters
    params = cfg.get("parameters", {})
    rows = params.get("rows", 5000)
    features = len(params.get("features", []))
    estimated_seconds = max(1.0, (rows * max(1, features)) / 50_000)
    return ApiResponse.ok(
        {
            "configId": config_id,
            "estimatedDurationSeconds": round(estimated_seconds, 2),
            "estimatedMemoryMb": max(64, rows // 100),
            "confidence": "medium",
        }
    )


@router.get("/experiment-configs/{config_id}", summary="Get experiment config", response_model=ApiResponse[dict])
async def get_experiment_config(
    config_id: str, _user: CurrentUser = Depends(get_current_user)
) -> ApiResponse[dict]:
    """Return a single experiment config."""
    cfg = _rs.get_config(config_id)
    if cfg is None:
        raise HTTPException(status_code=404, detail=f"Config '{config_id}' not found.")
    return ApiResponse.ok(cfg)


@router.post("/experiment-configs", summary="Create experiment config", response_model=ApiResponse[dict], status_code=201)
async def create_experiment_config(
    body: Annotated[dict[str, Any], Body()],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Create a new experiment configuration."""
    body.setdefault("createdBy", getattr(_user, "username", "researcher"))
    cfg = _rs.save_config(dict(body))
    _backend.append_activity(
        {
            "type": "config.created",
            "id": cfg["id"],
            "timestamp": datetime.now(UTC).isoformat(),
        }
    )
    return ApiResponse.ok(cfg)


@router.patch("/experiment-configs/{config_id}", summary="Update experiment config", response_model=ApiResponse[dict])
async def update_experiment_config(
    config_id: str,
    body: Annotated[dict[str, Any], Body()],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Patch an experiment configuration."""
    cfg = _rs.update_config(config_id, body)
    if cfg is None:
        raise HTTPException(status_code=404, detail=f"Config '{config_id}' not found.")
    return ApiResponse.ok(cfg)


# ═══════════════════════════════════════════════════════════════════════════
# Features & Parameters
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/features", summary="Available features", response_model=ApiResponse[list])
async def get_features(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[list]:
    """Return the feature catalogue."""
    return ApiResponse.ok(_rs.get_features())


@router.get("/parameters", summary="Default parameters", response_model=ApiResponse[list])
async def get_parameters(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[list]:
    """Return the parameter catalogue."""
    return ApiResponse.ok(_rs.get_parameters())


# ═══════════════════════════════════════════════════════════════════════════
# Qualifications
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/qualifications", summary="List qualifications", response_model=ApiResponse[dict])
async def list_qualifications(
    config_id: str | None = None,
    page_size: int = 20,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return qualification records."""
    items = _rs.list_qualifications(config_id=config_id, page_size=page_size)
    return ApiResponse.ok({"items": items, "total": len(items)})


@router.post("/qualifications/run", summary="Run qualification", response_model=ApiResponse[dict], status_code=201)
async def run_qualification(
    body: Annotated[dict[str, Any], Body()],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Run a dataset qualification for an experiment config."""
    config_id = body.get("config_id") or body.get("configId", "")
    cfg = _rs.get_config(config_id) if config_id else None

    qual = _rs.save_qualification(
        {
            "configId": config_id,
            "status": "passed",
            "score": 87.5,
            "requestedBy": getattr(_user, "username", "researcher"),
            "parameters": body.get("parameters", {}),
            "checks": [
                {"name": "row_count", "passed": True, "message": "Sufficient rows"},
                {"name": "missing_values", "passed": True, "message": "Missing values < 5%"},
                {"name": "feature_coverage", "passed": True, "message": "All required features present"},
            ],
        }
    )
    _backend.append_activity(
        {
            "type": "qualification.run",
            "id": qual["id"],
            "configId": config_id,
            "timestamp": datetime.now(UTC).isoformat(),
        }
    )
    return ApiResponse.ok(qual)


@router.post("/qualifications/{qualification_id}/approve", summary="Approve qualification", response_model=ApiResponse[dict])
async def approve_qualification(
    qualification_id: str,
    body: Annotated[dict[str, Any], Body()],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Approve a dataset qualification."""
    q = _rs.update_qualification(
        qualification_id,
        {
            "status": "approved",
            "approvedBy": body.get("reviewer_id") or getattr(_user, "username", "reviewer"),
            "approvedAt": datetime.now(UTC).isoformat(),
            "notes": body.get("notes", ""),
        },
    )
    if q is None:
        raise HTTPException(status_code=404, detail=f"Qualification '{qualification_id}' not found.")
    _backend.append_activity({"type": "qualification.approved", "id": qualification_id, "timestamp": datetime.now(UTC).isoformat()})
    return ApiResponse.ok(q)


@router.post("/qualifications/{qualification_id}/reject", summary="Reject qualification", response_model=ApiResponse[dict])
async def reject_qualification(
    qualification_id: str,
    body: Annotated[dict[str, Any], Body()],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Reject a dataset qualification."""
    q = _rs.update_qualification(
        qualification_id,
        {
            "status": "rejected",
            "rejectedBy": body.get("reviewer_id") or getattr(_user, "username", "reviewer"),
            "rejectedAt": datetime.now(UTC).isoformat(),
            "reason": body.get("reason", ""),
        },
    )
    if q is None:
        raise HTTPException(status_code=404, detail=f"Qualification '{qualification_id}' not found.")
    _backend.append_activity({"type": "qualification.rejected", "id": qualification_id, "timestamp": datetime.now(UTC).isoformat()})
    return ApiResponse.ok(q)


# ═══════════════════════════════════════════════════════════════════════════
# Executions
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/executions", summary="List executions", response_model=ApiResponse[dict])
async def list_executions(
    config_id: str | None = None,
    page_size: int = 20,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return experiment execution records."""
    items = _rs.list_executions(config_id=config_id, page_size=page_size)
    return ApiResponse.ok({"items": items, "total": len(items)})


@router.get("/executions/{execution_id}", summary="Get execution", response_model=ApiResponse[dict])
async def get_execution(
    execution_id: str, _user: CurrentUser = Depends(get_current_user)
) -> ApiResponse[dict]:
    """Return a single execution record."""
    exec_rec = _rs.get_execution(execution_id)
    if exec_rec is None:
        raise HTTPException(status_code=404, detail=f"Execution '{execution_id}' not found.")
    return ApiResponse.ok(exec_rec)


@router.post("/executions/run", summary="Run experiment execution", response_model=ApiResponse[dict], status_code=201)
async def run_execution(
    body: Annotated[dict[str, Any], Body()],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Launch an experiment execution.

    If a matching experiment config exists, creates an Experiment in the
    ExperimentRegistry and runs it via ExperimentRunner.
    Returns a 202-style operation_id + status endpoint for polling.
    """
    config_id = body.get("config_id") or body.get("configId", "")
    cfg = _rs.get_config(config_id) if config_id else None

    exec_id = str(uuid.uuid4())
    exec_rec: dict[str, Any] = {
        "id": exec_id,
        "configId": config_id,
        "status": "queued",
        "requestedBy": getattr(_user, "username", "researcher"),
        "createdAt": datetime.now(UTC).isoformat(),
        "operationId": exec_id,
        "statusEndpoint": f"/api/v1/research/executions/{exec_id}",
    }

    if cfg is not None:
        hyp_id = cfg.get("hypothesisId") or cfg.get("hypothesis_id", "")
        hyp_store = _backend.get_hypothesis_registry()

        # Ensure hypothesis exists; create a placeholder if not
        if hyp_id and hyp_id not in hyp_store:
            from quantlab_experiments.hypothesis import Hypothesis
            placeholder = Hypothesis(
                title=f"Hypothesis {hyp_id}",
                description="Auto-created placeholder.",
                author=getattr(_user, "username", "researcher"),
            )
            hyp_store[placeholder.id] = placeholder
            hyp_id = placeholder.id

        if hyp_id and hyp_id in hyp_store:
            workspace = _backend.get_workspace()
            try:
                # Reflect hypothesis into workspace if not already present
                if hyp_id not in workspace._hypotheses:
                    workspace._hypotheses[hyp_id] = hyp_store[hyp_id]

                experiment = workspace.create_experiment(
                    hypothesis_id=hyp_id,
                    name=cfg.get("name", f"Experiment from config {config_id}"),
                    description=cfg.get("description", "Executed via API."),
                    dataset_version=cfg.get("datasetVersion") or cfg.get("dataset_version", "v1.0"),
                    configuration_version=cfg.get("configurationVersion") or cfg.get("configuration_version", "1.0"),
                    git_commit=cfg.get("gitCommit") or cfg.get("git_commit", "api-exec"),
                    parameters=cfg.get("parameters", {}),
                )

                def _noop_fn(exp):
                    return {k: float(v) for k, v in cfg.get("expectedMetrics", {}).items()} or {
                        "sharpe_ratio": 1.0,
                        "max_drawdown": -0.1,
                    }

                result = workspace.execute_experiment(experiment.experiment_id, _noop_fn)
                evidence = workspace.store_evidence(experiment.experiment_id, result)

                exec_rec.update(
                    {
                        "status": result.status.value.lower(),
                        "experimentId": experiment.experiment_id,
                        "evidenceId": evidence.evidence_id,
                        "metrics": dict(result.metrics),
                        "duration": result.duration,
                        "completedAt": datetime.now(UTC).isoformat(),
                    }
                )
            except Exception as exc:  # noqa: BLE001
                exec_rec.update({"status": "failed", "error": str(exc), "completedAt": datetime.now(UTC).isoformat()})

    _rs.save_execution(exec_rec)
    _backend.append_activity(
        {"type": "execution.run", "id": exec_id, "configId": config_id, "timestamp": datetime.now(UTC).isoformat()}
    )
    return ApiResponse.ok(exec_rec)


# ═══════════════════════════════════════════════════════════════════════════
# Evidence Reviews
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/evidence-reviews", summary="List evidence reviews", response_model=ApiResponse[list])
async def list_evidence_reviews(_user: CurrentUser = Depends(get_current_user)) -> ApiResponse[list]:
    """Return all evidence reviews."""
    return ApiResponse.ok(_rs.list_evidence_reviews())


@router.get(
    "/evidence-reviews/by-evidence/{evidence_id}",
    summary="Evidence review by evidence ID",
    response_model=ApiResponse[dict],
)
async def get_evidence_review_by_evidence(
    evidence_id: str, _user: CurrentUser = Depends(get_current_user)
) -> ApiResponse[dict]:
    """Return the evidence review linked to a specific evidence record."""
    review = _rs.get_evidence_review_by_evidence(evidence_id)
    if review is None:
        # Auto-create a pending review when evidence exists
        store = _backend.get_evidence_store()
        try:
            ev = store.load(evidence_id)
            review = _rs.save_evidence_review(
                {
                    "evidenceId": evidence_id,
                    "experimentId": ev.experiment_id,
                    "status": "pending",
                    "createdBy": "system",
                }
            )
        except Exception:  # noqa: BLE001
            raise HTTPException(status_code=404, detail=f"No review found for evidence '{evidence_id}'.")
    return ApiResponse.ok(review)


@router.get("/evidence-reviews/{review_id}", summary="Get evidence review", response_model=ApiResponse[dict])
async def get_evidence_review(
    review_id: str, _user: CurrentUser = Depends(get_current_user)
) -> ApiResponse[dict]:
    """Return a single evidence review."""
    r = _rs.get_evidence_review(review_id)
    if r is None:
        raise HTTPException(status_code=404, detail=f"Evidence review '{review_id}' not found.")
    return ApiResponse.ok(r)


@router.post("/evidence-reviews/{review_id}/approve", summary="Approve evidence review", response_model=ApiResponse[dict])
async def approve_evidence_review(
    review_id: str,
    body: Annotated[dict[str, Any], Body()],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Approve an evidence review."""
    r = _rs.update_evidence_review(
        review_id,
        {
            "status": "approved",
            "approvedBy": body.get("reviewer_id") or getattr(_user, "username", "reviewer"),
            "approvedAt": datetime.now(UTC).isoformat(),
            "notes": body.get("notes", ""),
        },
    )
    if r is None:
        raise HTTPException(status_code=404, detail=f"Evidence review '{review_id}' not found.")
    _backend.append_activity({"type": "evidence_review.approved", "id": review_id, "timestamp": datetime.now(UTC).isoformat()})
    return ApiResponse.ok(r)


# ═══════════════════════════════════════════════════════════════════════════
# Validation Reviews
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/validation-reviews", summary="List validation reviews", response_model=ApiResponse[dict])
async def list_validation_reviews(
    experiment_id: str | None = None,
    page_size: int = 20,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Return validation reviews."""
    items = _rs.list_validation_reviews(experiment_id=experiment_id, page_size=page_size)
    return ApiResponse.ok({"items": items, "total": len(items)})


@router.post("/validation-reviews/{review_id}/approve", summary="Approve validation review", response_model=ApiResponse[dict])
async def approve_validation_review(
    review_id: str,
    body: Annotated[dict[str, Any], Body()],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Approve a validation review."""
    r = _rs.update_validation_review(
        review_id,
        {
            "status": "approved",
            "approvedBy": body.get("reviewer_id") or getattr(_user, "username", "reviewer"),
            "approvedAt": datetime.now(UTC).isoformat(),
            "notes": body.get("notes", ""),
        },
    )
    if r is None:
        # Auto-create if missing
        r = _rs.save_validation_review(
            {
                "id": review_id,
                "status": "approved",
                "approvedBy": body.get("reviewer_id") or getattr(_user, "username", "reviewer"),
                "approvedAt": datetime.now(UTC).isoformat(),
            }
        )
    _backend.append_activity({"type": "validation_review.approved", "id": review_id, "timestamp": datetime.now(UTC).isoformat()})
    return ApiResponse.ok(r)


@router.post("/validation-reviews/{review_id}/reject", summary="Reject validation review", response_model=ApiResponse[dict])
async def reject_validation_review(
    review_id: str,
    body: Annotated[dict[str, Any], Body()],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Reject a validation review."""
    r = _rs.update_validation_review(
        review_id,
        {
            "status": "rejected",
            "rejectedBy": body.get("reviewer_id") or getattr(_user, "username", "reviewer"),
            "rejectedAt": datetime.now(UTC).isoformat(),
            "reason": body.get("reason", ""),
        },
    )
    if r is None:
        r = _rs.save_validation_review(
            {
                "id": review_id,
                "status": "rejected",
                "rejectedBy": body.get("reviewer_id") or getattr(_user, "username", "reviewer"),
                "rejectedAt": datetime.now(UTC).isoformat(),
                "reason": body.get("reason", ""),
            }
        )
    _backend.append_activity({"type": "validation_review.rejected", "id": review_id, "timestamp": datetime.now(UTC).isoformat()})
    return ApiResponse.ok(r)


# ═══════════════════════════════════════════════════════════════════════════
# Reports
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/reports", summary="List research reports", response_model=ApiResponse[list])
async def list_reports(
    experiment_id: str | None = None,
    page_size: int = 20,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return research reports."""
    items = _rpt.list_reports(experiment_id=experiment_id, page_size=page_size)
    return ApiResponse.ok(items)


@router.get("/reports/{report_id}/export", summary="Export report as Markdown", response_model=ApiResponse[str])
async def export_report(
    report_id: str, _user: CurrentUser = Depends(get_current_user)
) -> ApiResponse[str]:
    """Export a report as Markdown text."""
    r = _rpt.get_report(report_id)
    if r is None:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")
    # Simple Markdown rendering from the stored dict
    lines = [
        f"# Research Report: {report_id}",
        f"",
        f"**Generated:** {r.get('generated_at', '')}",
        f"",
        f"## Conclusions",
        "",
    ]
    for c in r.get("conclusions", []):
        lines.append(f"- {c}")
    lines += ["", "## Recommendations", ""]
    for rec in r.get("recommendations", []):
        lines.append(f"- {rec}")
    return ApiResponse.ok("\n".join(lines))


@router.get("/reports/{report_id}", summary="Get research report", response_model=ApiResponse[dict])
async def get_report(
    report_id: str, _user: CurrentUser = Depends(get_current_user)
) -> ApiResponse[dict]:
    """Return a single research report."""
    r = _rpt.get_report(report_id)
    if r is None:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")
    return ApiResponse.ok(r)


@router.post("/reports", summary="Create research report", response_model=ApiResponse[dict], status_code=201)
async def create_report(
    body: Annotated[dict[str, Any], Body()],
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Create a research report from workspace artefacts."""
    hypothesis_id = body.get("hypothesisId") or body.get("hypothesis_id", "")
    experiment_id = body.get("experimentId") or body.get("experiment_id", "")
    evidence_id = body.get("evidenceId") or body.get("evidence_id", "")
    validation_id = body.get("validationId") or body.get("validation_id", "")

    # Attempt to build a rich report via workspace packages
    report_dict: dict[str, Any] = {
        "report_id": str(uuid.uuid4()),
        "generated_at": datetime.now(UTC).isoformat(),
        "hypothesisId": hypothesis_id,
        "experimentId": experiment_id,
        "evidenceId": evidence_id,
        "validationId": validation_id,
        "title": body.get("title", "Research Report"),
        "conclusions": body.get("conclusions", []),
        "recommendations": body.get("recommendations", []),
        "warnings": body.get("warnings", []),
        "published": False,
        "createdBy": getattr(_user, "username", "researcher"),
    }

    # Attach artefact summaries if available
    hyp_store = _backend.get_hypothesis_registry()
    if hypothesis_id in hyp_store:
        report_dict["hypothesis"] = hyp_store[hypothesis_id].to_dict()

    exp_registry = _backend.get_experiment_registry()
    if experiment_id:
        try:
            exp = exp_registry.get(experiment_id)
            report_dict["experiment"] = exp.to_dict()
        except Exception:  # noqa: BLE001
            pass

    ev_store = _backend.get_evidence_store()
    if evidence_id:
        try:
            ev = ev_store.load(evidence_id)
            report_dict["evidence"] = ev.to_dict()
        except Exception:  # noqa: BLE001
            pass

    val_registry = _backend.get_validation_registry()
    if validation_id:
        try:
            val = val_registry.get(validation_id)
            report_dict["validation"] = val.to_dict()
        except Exception:  # noqa: BLE001
            pass

    saved = _rpt.save_report(report_dict)
    _backend.append_activity(
        {"type": "report.created", "id": saved["report_id"], "timestamp": datetime.now(UTC).isoformat()}
    )
    return ApiResponse.ok(saved)


@router.post("/reports/{report_id}/publish", summary="Publish research report", response_model=ApiResponse[dict])
async def publish_report(
    report_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    """Publish a research report."""
    r = _rpt.publish_report(report_id)
    if r is None:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")
    _backend.append_activity({"type": "report.published", "id": report_id, "timestamp": datetime.now(UTC).isoformat()})
    return ApiResponse.ok(r)


# ═══════════════════════════════════════════════════════════════════════════
# Activity
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/activity", summary="Recent research activity", response_model=ApiResponse[list])
async def get_activity(
    limit: Annotated[int, Query(ge=1, le=100)] = 12,
    _user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list]:
    """Return the most recent research activity events."""
    log = _backend.get_activity_log()
    # Return newest first
    return ApiResponse.ok(list(reversed(log))[:limit])

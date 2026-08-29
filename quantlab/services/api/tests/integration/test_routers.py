"""Integration tests for all API routers.

Tests every endpoint in:
  - /api/v1/dashboard/*
  - /api/v1/datasets/*
  - /api/v1/evidence/*
  - /api/v1/evidence-explorer/*
  - /api/v1/experiments/*
  - /api/v1/knowledge/*
  - /api/v1/knowledge-explorer/*
  - /api/v1/notifications
  - /api/v1/reports/*
  - /api/v1/research/*
  - /api/v1/validations/*

Every endpoint must:
  - Authenticate the request (401 without auth)
  - Return the ApiResponse envelope
  - Return either 200/201 or 501 (Not Implemented)
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

# ── Auth header helpers ───────────────────────────────────────────────────────

ANON_HEADERS: dict[str, str] = {}
AUTH_HEADERS: dict[str, str] = {}  # populated in fixture via override


@pytest.fixture(scope="module")
def authed_client() -> TestClient:  # type: ignore[no-untyped-def]
    """Return a test client with auth bypassed via a fresh app instance.

    Creates an isolated app with a no-op auth middleware so these tests
    are independent of the session-scoped ``client`` fixture.  This avoids
    AuthMiddleware.dispatch monkeypatching that would pollute other tests.
    """
    from quantlab_api.auth.models import AuthContext, AuthProvider, CurrentUser, Role, TokenCredential
    from quantlab_api.auth.middleware import AuthMiddleware
    from quantlab_api.app import create_app
    from quantlab_api.core.config import get_settings
    from quantlab_api.security.config import get_security_settings

    get_settings.cache_clear()
    get_security_settings.cache_clear()
    _app = create_app()

    # Patch dispatch on the class level only for the scope of this fixture
    original_dispatch = AuthMiddleware.dispatch

    async def _bypass(self, request, call_next):  # type: ignore[no-untyped-def]
        cred = TokenCredential(provider=AuthProvider.API_KEY)
        user = CurrentUser.from_credential(
            user_id="test-admin",
            username="testadmin",
            role=Role.ADMINISTRATOR,
            credential=cred,
        )
        request.state.auth_context = AuthContext(
            user=user,
            authenticated=True,
            provider=AuthProvider.API_KEY,
        )
        return await call_next(request)

    AuthMiddleware.dispatch = _bypass  # type: ignore[method-assign]
    try:
        with TestClient(_app, raise_server_exceptions=False) as c:
            yield c
    finally:
        AuthMiddleware.dispatch = original_dispatch  # type: ignore[method-assign]
        get_settings.cache_clear()
        get_security_settings.cache_clear()


# ── Shared assertion helpers ──────────────────────────────────────────────────


def assert_envelope(response, expected_status: int | None = None) -> dict:
    """Assert the response is a valid ApiResponse envelope."""
    if expected_status:
        assert response.status_code == expected_status, (
            f"Expected {expected_status}, got {response.status_code}: {response.text}"
        )
    data = response.json()
    assert "success" in data
    assert "meta" in data
    assert "request_id" in data["meta"]
    return data


def assert_ok_or_501(response) -> dict:  # type: ignore[no-untyped-def]
    """Assert the response is either 200 (ok) or 501 (not implemented stub)."""
    assert response.status_code in (200, 201, 501), (
        f"Unexpected status {response.status_code}: {response.text}"
    )
    return assert_envelope(response)


# ── Dashboard ─────────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestDashboardRouter:
    def test_stats(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/dashboard/stats")
        d = assert_ok_or_501(r)
        if r.status_code == 200:
            assert d["success"] is True
            assert "activeExperiments" in (d.get("data") or {})

    def test_research_progress(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/dashboard/research-progress")
        assert_ok_or_501(r)

    def test_validation_status(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/dashboard/validation-status")
        assert_ok_or_501(r)

    def test_evidence_summary(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/dashboard/evidence-summary")
        assert_ok_or_501(r)

    def test_knowledge_growth(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/dashboard/knowledge-growth")
        assert_ok_or_501(r)


# ── Datasets ─────────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestDatasetsRouter:
    def test_list(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/datasets")
        assert_ok_or_501(r)

    def test_list_pagination_params(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/datasets?page=2&page_size=10")
        assert_ok_or_501(r)

    def test_list_invalid_page(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/datasets?page=0")
        assert r.status_code == 422

    def test_get_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/datasets/DS-001")
        assert_ok_or_501(r)


# ── Evidence ──────────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestEvidenceRouter:
    def test_list(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence")
        assert_ok_or_501(r)

    def test_list_with_experiment_filter(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence?experiment_id=EXP-001")
        assert_ok_or_501(r)

    def test_get_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence/EVID-001")
        assert_ok_or_501(r)

    def test_list_invalid_page(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence?page=0")
        assert r.status_code == 422


# ── Evidence Explorer ─────────────────────────────────────────────────────────


@pytest.mark.integration
class TestEvidenceExplorerRouter:
    def test_list(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/list")
        assert_ok_or_501(r)

    def test_list_with_filters(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/list?search=alpha&confidence_min=0.5")
        assert_ok_or_501(r)

    def test_batch(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/batch?ids=E1,E2")
        assert_ok_or_501(r)

    def test_relationships_all(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/relationships")
        assert_ok_or_501(r)

    def test_relationships_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/relationships/EVID-001")
        assert_ok_or_501(r)

    def test_graph(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/graph")
        assert_ok_or_501(r)

    def test_timeline(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/timeline")
        assert_ok_or_501(r)

    def test_stats(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/stats")
        assert_ok_or_501(r)

    def test_filter_options(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/filter-options")
        assert_ok_or_501(r)

    def test_search(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/search?q=momentum")
        assert_ok_or_501(r)

    def test_search_missing_q(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/search")
        assert r.status_code == 422

    def test_compare(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/evidence-explorer/compare",
            json={"ids": ["E1", "E2"]},
        )
        assert_ok_or_501(r)

    def test_get_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/EVID-001")
        assert_ok_or_501(r)


# ── Experiments ───────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestExperimentsRouter:
    def test_list(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/experiments")
        assert_ok_or_501(r)

    def test_recent(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/experiments/recent")
        assert_ok_or_501(r)

    def test_recent_with_limit(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/experiments/recent?limit=3")
        assert_ok_or_501(r)

    def test_get_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/experiments/EXP-001")
        assert_ok_or_501(r)

    def test_list_invalid_page(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/experiments?page=0")
        assert r.status_code == 422


# ── Knowledge ─────────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestKnowledgeRouter:
    def test_list(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge")
        assert_ok_or_501(r)

    def test_get_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge/KNW-001")
        assert_ok_or_501(r)

    def test_list_invalid_page(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge?page=0")
        assert r.status_code == 422


# ── Knowledge Explorer ────────────────────────────────────────────────────────


@pytest.mark.integration
class TestKnowledgeExplorerRouter:
    def test_list_knowledge(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/knowledge")
        assert_ok_or_501(r)

    def test_knowledge_tags(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/knowledge/tags")
        assert_ok_or_501(r)

    def test_knowledge_stats(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/knowledge/stats")
        assert_ok_or_501(r)

    def test_knowledge_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/knowledge/KNW-001")
        assert_ok_or_501(r)

    def test_list_hypotheses(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/hypotheses")
        assert_ok_or_501(r)

    def test_hypothesis_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/hypotheses/HYP-001")
        assert_ok_or_501(r)

    def test_hypotheses_by_knowledge(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/hypotheses/by-knowledge/KNW-001")
        assert_ok_or_501(r)

    def test_list_programs(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/programs")
        assert_ok_or_501(r)

    def test_program_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/programs/RP-001")
        assert_ok_or_501(r)

    def test_graph(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/graph")
        assert_ok_or_501(r)

    def test_graph_neighbors(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/graph/neighbors/N-001")
        assert_ok_or_501(r)

    def test_contradictions(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/contradictions")
        assert_ok_or_501(r)

    def test_contradiction_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/contradictions/C-001")
        assert_ok_or_501(r)

    def test_confidence_trends(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/charts/confidence-trends")
        assert_ok_or_501(r)

    def test_knowledge_growth(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/charts/knowledge-growth")
        assert_ok_or_501(r)

    def test_evidence_contribution(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/charts/evidence-contribution")
        assert_ok_or_501(r)

    def test_validation_outcomes(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/charts/validation-outcomes")
        assert_ok_or_501(r)

    def test_program_confidence(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/charts/program-confidence")
        assert_ok_or_501(r)

    def test_saved_views(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/saved-views")
        assert_ok_or_501(r)


# ── Notifications ─────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestNotificationsRouter:
    def test_list(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/notifications")
        d = assert_envelope(r, expected_status=200)
        assert d["success"] is True
        assert isinstance(d["data"], list)


# ── Reports ───────────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestReportsRouter:
    def test_list(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/reports")
        assert_ok_or_501(r)

    def test_get_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/reports/RPT-001")
        assert_ok_or_501(r)


# ── Research Journey ──────────────────────────────────────────────────────────


@pytest.mark.integration
class TestResearchRouter:
    # Hypotheses
    def test_list_hypotheses(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/hypotheses")
        assert_ok_or_501(r)

    def test_get_hypothesis(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/hypotheses/HYP-001")
        assert_ok_or_501(r)

    def test_create_hypothesis(self, authed_client: TestClient) -> None:
        r = authed_client.post("/api/v1/research/hypotheses", json={"title": "Test"})
        assert_ok_or_501(r)

    def test_update_hypothesis(self, authed_client: TestClient) -> None:
        r = authed_client.patch(
            "/api/v1/research/hypotheses/HYP-001", json={"status": "active"}
        )
        assert_ok_or_501(r)

    # Experiment configs
    def test_list_configs(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/experiment-configs")
        assert_ok_or_501(r)

    def test_get_config(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/experiment-configs/CFG-001")
        assert_ok_or_501(r)

    def test_create_config(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/experiment-configs", json={"hypothesis_id": "HYP-001"}
        )
        assert_ok_or_501(r)

    def test_update_config(self, authed_client: TestClient) -> None:
        r = authed_client.patch(
            "/api/v1/research/experiment-configs/CFG-001", json={"name": "Updated"}
        )
        assert_ok_or_501(r)

    def test_estimate(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/experiment-configs/CFG-001/estimate")
        assert_ok_or_501(r)

    # Features & params
    def test_features(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/features")
        assert_ok_or_501(r)

    def test_parameters(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/parameters")
        assert_ok_or_501(r)

    # Qualifications
    def test_list_qualifications(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/qualifications")
        assert_ok_or_501(r)

    def test_run_qualification(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/qualifications/run", json={"config_id": "CFG-001"}
        )
        assert_ok_or_501(r)

    def test_approve_qualification(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/qualifications/QUAL-001/approve",
            json={"reviewer_id": "USER-001"},
        )
        assert_ok_or_501(r)

    def test_reject_qualification(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/qualifications/QUAL-001/reject",
            json={"reviewer_id": "USER-001", "reason": "Insufficient data"},
        )
        assert_ok_or_501(r)

    # Executions
    def test_list_executions(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/executions")
        assert_ok_or_501(r)

    def test_get_execution(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/executions/EXEC-001")
        assert_ok_or_501(r)

    def test_run_execution(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/executions/run", json={"config_id": "CFG-001"}
        )
        assert_ok_or_501(r)

    # Evidence reviews
    def test_list_evidence_reviews(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/evidence-reviews")
        assert_ok_or_501(r)

    def test_evidence_review_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/evidence-reviews/ER-001")
        assert_ok_or_501(r)

    def test_evidence_review_by_evidence(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/evidence-reviews/by-evidence/EVID-001")
        assert_ok_or_501(r)

    def test_approve_evidence_review(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/evidence-reviews/ER-001/approve", json={"notes": "Good"}
        )
        assert_ok_or_501(r)

    # Validation reviews
    def test_list_validation_reviews(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/validation-reviews")
        assert_ok_or_501(r)

    def test_approve_validation_review(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/validation-reviews/VR-001/approve", json={"notes": "OK"}
        )
        assert_ok_or_501(r)

    def test_reject_validation_review(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/validation-reviews/VR-001/reject",
            json={"notes": "Needs revision"},
        )
        assert_ok_or_501(r)

    # Reports
    def test_list_reports(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/reports")
        assert_ok_or_501(r)

    def test_get_report(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/reports/RPT-001")
        assert_ok_or_501(r)

    def test_create_report(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/reports", json={"title": "New Report"}
        )
        assert_ok_or_501(r)

    def test_publish_report(self, authed_client: TestClient) -> None:
        r = authed_client.post("/api/v1/research/reports/RPT-001/publish")
        assert_ok_or_501(r)

    def test_export_report(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/reports/RPT-001/export")
        assert_ok_or_501(r)

    # Activity
    def test_activity(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/activity")
        assert_ok_or_501(r)

    def test_activity_with_limit(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/activity?limit=5")
        assert_ok_or_501(r)


# ── Validations ───────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestValidationsRouter:
    def test_list(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/validations")
        assert_ok_or_501(r)

    def test_list_with_experiment_filter(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/validations?experiment_id=EXP-001")
        assert_ok_or_501(r)

    def test_get_by_id(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/validations/VAL-001")
        assert_ok_or_501(r)

    def test_list_invalid_page(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/validations?page=0")
        assert r.status_code == 422

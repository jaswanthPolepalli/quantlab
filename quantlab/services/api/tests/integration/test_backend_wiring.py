"""M015 – Backend Wiring Integration Tests.

Verifies that every previously-501 endpoint is now backed by a real
implementation.  Tests exercise the full Studio → API → Python package
chain:

    Studio (TestClient) → FastAPI router → Backend service singleton
    → quantlab_experiments / quantlab_evidence / quantlab_knowledge
      / quantlab_validation / quantlab_research

Coverage target: 95% of all wired routes.

Rules:
- No 501 responses are acceptable.
- Every response must be an ApiResponse envelope (success, data, meta).
- All write operations must round-trip via the matching read operation.
"""

from __future__ import annotations

import tempfile
import os
import pytest
from fastapi.testclient import TestClient


# ────────────────────────────────────────────────────────────────────────────
# Shared authed client fixture (module-scoped for speed)
# ────────────────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def authed_client() -> TestClient:  # type: ignore[return]
    """Return a TestClient with auth bypassed and an isolated temp data dir."""
    from quantlab_api.auth.models import AuthContext, AuthProvider, CurrentUser, Role, TokenCredential
    from quantlab_api.auth.middleware import AuthMiddleware
    from quantlab_api.app import create_app
    from quantlab_api.core.config import get_settings
    from quantlab_api.security.config import get_security_settings

    # Use a fresh temp dir so tests never clash with dev data
    tmp_dir = tempfile.mkdtemp(prefix="quantlab_test_")
    os.environ["QUANTLAB_DATA_DIR"] = tmp_dir

    # Reset singletons so they pick up the new data dir
    import quantlab_api.services.backend as _backend
    _backend._dispatcher_instance = None
    _backend._exp_registry_instance = None
    _backend._evidence_store_instance = None
    _backend._knowledge_engine_instance = None
    _backend._val_registry_instance = None
    _backend._workspace_instance = None
    _backend._hyp_store.clear()
    _backend._activity_log.clear()

    import quantlab_api.services.research_store as _rs
    _rs._inited = False
    _rs._experiment_configs.clear()
    _rs._qualifications.clear()
    _rs._executions.clear()
    _rs._evidence_reviews.clear()
    _rs._validation_reviews.clear()

    import quantlab_api.services.report_store as _rpt
    _rpt._reports.clear()
    _rpt._loaded = False

    get_settings.cache_clear()
    get_security_settings.cache_clear()
    _app = create_app()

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
        # Clean up env
        os.environ.pop("QUANTLAB_DATA_DIR", None)


# ────────────────────────────────────────────────────────────────────────────
# Helpers
# ────────────────────────────────────────────────────────────────────────────

def ok(response, expected_status: int = 200) -> dict:
    """Assert response is successful and return parsed body."""
    assert response.status_code == expected_status, (
        f"Expected {expected_status}, got {response.status_code}: {response.text}"
    )
    body = response.json()
    assert body.get("success") is True, f"success=False: {body}"
    assert "meta" in body
    assert "request_id" in body["meta"]
    assert body.get("data") is not None
    return body


def assert_no_501(response) -> None:
    assert response.status_code != 501, (
        f"Got 501 Not Implemented – backend not wired: {response.text}"
    )


# ════════════════════════════════════════════════════════════════════════════
# Dashboard – real counters from backend packages
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestDashboardWired:
    def test_stats_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/dashboard/stats")
        assert_no_501(r)
        body = ok(r)
        data = body["data"]
        assert "activeExperiments" in data
        assert "pendingValidations" in data
        assert "totalEvidence" in data
        assert "knowledgeEntries" in data
        assert "experimentsThisWeek" in data
        assert "successRate" in data
        assert isinstance(data["successRate"], (int, float))

    def test_research_progress_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/dashboard/research-progress")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_validation_status_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/dashboard/validation-status")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_evidence_summary_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/dashboard/evidence-summary")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_knowledge_growth_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/dashboard/knowledge-growth")
        assert_no_501(r)
        # Returns dict with series + snapshot
        assert body := body if (body := ok(r)) else None  # noqa: SIM210
        data = ok(r)["data"]
        # May be list or dict depending on content
        assert data is not None


# ════════════════════════════════════════════════════════════════════════════
# Research workflow end-to-end
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestResearchWorkflowE2E:
    """Full research workflow: Hypothesis → Config → Execution → Evidence → Report."""

    hypothesis_id: str = ""
    config_id: str = ""
    execution_id: str = ""
    evidence_id: str = ""
    report_id: str = ""

    # ── Hypotheses ──────────────────────────────────────────────────────────

    def test_create_hypothesis(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/hypotheses",
            json={
                "title": "SMA Crossover Outperforms Buy-and-Hold",
                "description": "A 20/50 SMA crossover strategy beats buy-and-hold on SPY.",
                "author": "test-researcher",
                "tags": ["sma", "crossover", "spy"],
                "expectedOutcomes": ["Sharpe > 1.0"],
                "successCriteria": ["Sharpe >= 1.0"],
            },
        )
        assert_no_501(r)
        body = ok(r, expected_status=201)
        assert body["data"]["title"] == "SMA Crossover Outperforms Buy-and-Hold"
        TestResearchWorkflowE2E.hypothesis_id = body["data"]["id"]

    def test_list_hypotheses(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/hypotheses")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)
        assert len(body["data"]) >= 1

    def test_get_hypothesis(self, authed_client: TestClient) -> None:
        hyp_id = TestResearchWorkflowE2E.hypothesis_id
        if not hyp_id:
            pytest.skip("Hypothesis not created")
        r = authed_client.get(f"/api/v1/research/hypotheses/{hyp_id}")
        assert_no_501(r)
        body = ok(r)
        assert body["data"]["id"] == hyp_id

    def test_update_hypothesis(self, authed_client: TestClient) -> None:
        hyp_id = TestResearchWorkflowE2E.hypothesis_id
        if not hyp_id:
            pytest.skip("Hypothesis not created")
        r = authed_client.patch(
            f"/api/v1/research/hypotheses/{hyp_id}",
            json={"tags": ["sma", "crossover", "spy", "updated"]},
        )
        assert_no_501(r)
        body = ok(r)
        assert "updated" in body["data"].get("tags", [])

    # ── Experiment Configs ───────────────────────────────────────────────────

    def test_create_experiment_config(self, authed_client: TestClient) -> None:
        hyp_id = TestResearchWorkflowE2E.hypothesis_id
        r = authed_client.post(
            "/api/v1/research/experiment-configs",
            json={
                "hypothesisId": hyp_id,
                "name": "SMA Crossover Config v1",
                "description": "Test configuration for SMA crossover.",
                "datasetVersion": "SPY-daily-v2",
                "configurationVersion": "cfg-1.0",
                "gitCommit": "abc1234",
                "parameters": {"fast_window": 20, "slow_window": 50},
            },
        )
        assert_no_501(r)
        body = ok(r, expected_status=201)
        assert "id" in body["data"]
        TestResearchWorkflowE2E.config_id = body["data"]["id"]

    def test_list_experiment_configs(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/experiment-configs")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]

    def test_get_experiment_config(self, authed_client: TestClient) -> None:
        cfg_id = TestResearchWorkflowE2E.config_id
        if not cfg_id:
            pytest.skip("Config not created")
        r = authed_client.get(f"/api/v1/research/experiment-configs/{cfg_id}")
        assert_no_501(r)
        body = ok(r)
        assert body["data"]["id"] == cfg_id

    def test_update_experiment_config(self, authed_client: TestClient) -> None:
        cfg_id = TestResearchWorkflowE2E.config_id
        if not cfg_id:
            pytest.skip("Config not created")
        r = authed_client.patch(
            f"/api/v1/research/experiment-configs/{cfg_id}",
            json={"name": "SMA Crossover Config v1 – Updated"},
        )
        assert_no_501(r)
        body = ok(r)
        assert "Updated" in body["data"]["name"]

    def test_execution_estimate(self, authed_client: TestClient) -> None:
        cfg_id = TestResearchWorkflowE2E.config_id
        if not cfg_id:
            pytest.skip("Config not created")
        r = authed_client.get(f"/api/v1/research/experiment-configs/{cfg_id}/estimate")
        assert_no_501(r)
        body = ok(r)
        assert "estimatedDurationSeconds" in body["data"]

    # ── Features & Parameters ────────────────────────────────────────────────

    def test_get_features(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/features")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)
        assert len(body["data"]) > 0
        assert "name" in body["data"][0]

    def test_get_parameters(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/parameters")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)
        assert len(body["data"]) > 0
        assert "name" in body["data"][0]

    # ── Qualifications ───────────────────────────────────────────────────────

    def test_run_qualification(self, authed_client: TestClient) -> None:
        cfg_id = TestResearchWorkflowE2E.config_id
        r = authed_client.post(
            "/api/v1/research/qualifications/run",
            json={"configId": cfg_id, "config_id": cfg_id},
        )
        assert_no_501(r)
        body = ok(r, expected_status=201)
        assert body["data"]["status"] in ("passed", "warning", "failed", "pending")
        self.__class__._qual_id = body["data"]["id"]

    def test_list_qualifications(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/qualifications")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]

    def test_approve_qualification(self, authed_client: TestClient) -> None:
        qual_id = getattr(self.__class__, "_qual_id", None)
        if not qual_id:
            pytest.skip("Qualification not created")
        r = authed_client.post(
            f"/api/v1/research/qualifications/{qual_id}/approve",
            json={"reviewer_id": "test-admin", "notes": "Looks good"},
        )
        assert_no_501(r)
        body = ok(r)
        assert body["data"]["status"] == "approved"

    # ── Executions ───────────────────────────────────────────────────────────

    def test_run_execution(self, authed_client: TestClient) -> None:
        cfg_id = TestResearchWorkflowE2E.config_id
        r = authed_client.post(
            "/api/v1/research/executions/run",
            json={"configId": cfg_id, "config_id": cfg_id},
        )
        assert_no_501(r)
        body = ok(r, expected_status=201)
        assert "id" in body["data"]
        assert "status" in body["data"]
        TestResearchWorkflowE2E.execution_id = body["data"]["id"]
        # Capture evidence_id if the execution completed synchronously
        if body["data"].get("evidenceId"):
            TestResearchWorkflowE2E.evidence_id = body["data"]["evidenceId"]

    def test_list_executions(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/executions")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]

    def test_get_execution(self, authed_client: TestClient) -> None:
        exec_id = TestResearchWorkflowE2E.execution_id
        if not exec_id:
            pytest.skip("Execution not created")
        r = authed_client.get(f"/api/v1/research/executions/{exec_id}")
        assert_no_501(r)
        body = ok(r)
        assert body["data"]["id"] == exec_id

    # ── Reports ──────────────────────────────────────────────────────────────

    def test_create_report(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/reports",
            json={
                "title": "SMA Crossover Research Report",
                "hypothesisId": TestResearchWorkflowE2E.hypothesis_id,
                "experimentId": TestResearchWorkflowE2E.execution_id,
                "conclusions": ["Hypothesis partially supported."],
                "recommendations": ["Extend to 10-year window."],
            },
        )
        assert_no_501(r)
        body = ok(r, expected_status=201)
        assert "report_id" in body["data"]
        TestResearchWorkflowE2E.report_id = body["data"]["report_id"]

    def test_list_research_reports(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/reports")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_get_research_report(self, authed_client: TestClient) -> None:
        rid = TestResearchWorkflowE2E.report_id
        if not rid:
            pytest.skip("Report not created")
        r = authed_client.get(f"/api/v1/research/reports/{rid}")
        assert_no_501(r)
        body = ok(r)
        assert body["data"]["report_id"] == rid

    def test_export_report(self, authed_client: TestClient) -> None:
        rid = TestResearchWorkflowE2E.report_id
        if not rid:
            pytest.skip("Report not created")
        r = authed_client.get(f"/api/v1/research/reports/{rid}/export")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], str)
        assert "Research Report" in body["data"]

    def test_publish_report(self, authed_client: TestClient) -> None:
        rid = TestResearchWorkflowE2E.report_id
        if not rid:
            pytest.skip("Report not created")
        r = authed_client.post(f"/api/v1/research/reports/{rid}/publish")
        assert_no_501(r)
        body = ok(r)
        assert body["data"].get("published") is True

    # ── Activity ─────────────────────────────────────────────────────────────

    def test_get_activity(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/activity")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)
        # Should have at least the hypothesis.created event
        assert len(body["data"]) >= 1
        types = [e.get("type") for e in body["data"]]
        assert "hypothesis.created" in types


# ════════════════════════════════════════════════════════════════════════════
# Experiments router – real ExperimentRegistry
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestExperimentsWired:
    def test_list_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/experiments")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]
        assert "total" in body["data"]
        assert isinstance(body["data"]["items"], list)

    def test_recent_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/experiments/recent?limit=3")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_get_unknown_returns_404(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/experiments/nonexistent-id")
        assert r.status_code == 404

    def test_pagination_params(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/experiments?page=1&page_size=5")
        assert_no_501(r)
        body = ok(r)
        assert body["data"]["pageSize"] == 5


# ════════════════════════════════════════════════════════════════════════════
# Evidence router – real EvidenceStore
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestEvidenceWired:
    def test_list_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]
        assert "total" in body["data"]

    def test_list_with_filter_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence?experiment_id=some-exp")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"]["items"], list)

    def test_get_unknown_returns_404(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence/nonexistent-id")
        assert r.status_code == 404

    def test_invalid_page_422(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence?page=0")
        assert r.status_code == 422


# ════════════════════════════════════════════════════════════════════════════
# Evidence Explorer – real EvidenceStore + Search
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestEvidenceExplorerWired:
    def test_list_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/list")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]

    def test_batch_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/batch?ids=id1,id2")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_relationships_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/relationships")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_graph_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/graph")
        assert_no_501(r)
        body = ok(r)
        assert "nodes" in body["data"]
        assert "edges" in body["data"]

    def test_timeline_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/timeline")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_stats_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/stats")
        assert_no_501(r)
        body = ok(r)
        assert "totalEvidence" in body["data"]

    def test_filter_options_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/filter-options")
        assert_no_501(r)
        body = ok(r)
        assert "tags" in body["data"]

    def test_search_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/search?q=sma")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_compare_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.post("/api/v1/evidence-explorer/compare", json={"ids": ["id1", "id2"]})
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_get_by_id_unknown_404(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/nonexistent")
        assert r.status_code == 404

    def test_search_missing_q_422(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/evidence-explorer/search")
        assert r.status_code == 422


# ════════════════════════════════════════════════════════════════════════════
# Knowledge router – real KnowledgeEngine
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestKnowledgeWired:
    def test_list_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]

    def test_get_unknown_404(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge/nonexistent")
        assert r.status_code == 404

    def test_invalid_page_422(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge?page=0")
        assert r.status_code == 422


# ════════════════════════════════════════════════════════════════════════════
# Knowledge Explorer – real KnowledgeEngine
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestKnowledgeExplorerWired:
    def test_tags_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/knowledge/tags")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_stats_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/knowledge/stats")
        assert_no_501(r)
        body = ok(r)
        assert "totalObjects" in body["data"]

    def test_list_knowledge_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/knowledge")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]

    def test_knowledge_detail_unknown_404(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/knowledge/nonexistent")
        assert r.status_code == 404

    def test_list_hypotheses_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/hypotheses")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]

    def test_hypotheses_by_knowledge_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/hypotheses/by-knowledge/some-id")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_hypothesis_unknown_404(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/hypotheses/nonexistent")
        assert r.status_code == 404

    def test_programs_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/programs")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_graph_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/graph")
        assert_no_501(r)
        body = ok(r)
        assert "nodes" in body["data"]
        assert "edges" in body["data"]

    def test_graph_neighbors_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/graph/neighbors/some-node")
        assert_no_501(r)
        body = ok(r)
        assert "neighbors" in body["data"]

    def test_contradictions_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/contradictions")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_confidence_trends_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/charts/confidence-trends")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_knowledge_growth_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/charts/knowledge-growth")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_evidence_contribution_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/charts/evidence-contribution")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_validation_outcomes_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/charts/validation-outcomes")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_program_confidence_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/charts/program-confidence")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_saved_views_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/knowledge-explorer/saved-views")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)


# ════════════════════════════════════════════════════════════════════════════
# Validations router – real ValidationRegistry
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestValidationsWired:
    def test_list_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/validations")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]

    def test_list_with_filter_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/validations?experiment_id=EXP-999")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"]["items"], list)

    def test_get_unknown_404(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/validations/nonexistent")
        assert r.status_code == 404

    def test_invalid_page_422(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/validations?page=0")
        assert r.status_code == 422


# ════════════════════════════════════════════════════════════════════════════
# Datasets router
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestDatasetsWired:
    def test_list_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/datasets")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]
        assert "total" in body["data"]

    def test_get_unknown_404(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/datasets/nonexistent-version")
        assert r.status_code == 404

    def test_invalid_page_422(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/datasets?page=0")
        assert r.status_code == 422


# ════════════════════════════════════════════════════════════════════════════
# Reports router
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestReportsWired:
    def test_list_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/reports")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]

    def test_get_unknown_404(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/reports/nonexistent-id")
        assert r.status_code == 404


# ════════════════════════════════════════════════════════════════════════════
# Validation reviews
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestValidationReviewsWired:
    def test_list_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/validation-reviews")
        assert_no_501(r)
        body = ok(r)
        assert "items" in body["data"]

    def test_approve_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/validation-reviews/auto-review-id/approve",
            json={"reviewer_id": "test-admin"},
        )
        assert_no_501(r)
        body = ok(r)
        assert body["data"]["status"] == "approved"

    def test_reject_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.post(
            "/api/v1/research/validation-reviews/auto-review-id-2/reject",
            json={"reviewer_id": "test-admin", "reason": "Insufficient evidence"},
        )
        assert_no_501(r)
        body = ok(r)
        assert body["data"]["status"] == "rejected"


# ════════════════════════════════════════════════════════════════════════════
# Evidence reviews
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestEvidenceReviewsWired:
    def test_list_no_501(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/evidence-reviews")
        assert_no_501(r)
        body = ok(r)
        assert isinstance(body["data"], list)

    def test_evidence_review_by_evidence_missing(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/evidence-reviews/by-evidence/nonexistent")
        assert r.status_code in (404, 200)  # 404 if evidence not found

    def test_get_evidence_review_missing_404(self, authed_client: TestClient) -> None:
        r = authed_client.get("/api/v1/research/evidence-reviews/totally-nonexistent-review")
        assert r.status_code == 404


# ════════════════════════════════════════════════════════════════════════════
# No 501s anywhere – comprehensive sweep
# ════════════════════════════════════════════════════════════════════════════

@pytest.mark.integration
class TestNo501Sweep:
    """Assert that no previously-501 endpoint returns 501 any more."""

    NO_501_ROUTES = [
        ("GET", "/api/v1/experiments"),
        ("GET", "/api/v1/experiments/recent"),
        ("GET", "/api/v1/evidence"),
        ("GET", "/api/v1/evidence-explorer/list"),
        ("GET", "/api/v1/evidence-explorer/relationships"),
        ("GET", "/api/v1/evidence-explorer/graph"),
        ("GET", "/api/v1/evidence-explorer/timeline"),
        ("GET", "/api/v1/evidence-explorer/stats"),
        ("GET", "/api/v1/evidence-explorer/filter-options"),
        ("GET", "/api/v1/knowledge"),
        ("GET", "/api/v1/knowledge-explorer/knowledge"),
        ("GET", "/api/v1/knowledge-explorer/knowledge/tags"),
        ("GET", "/api/v1/knowledge-explorer/knowledge/stats"),
        ("GET", "/api/v1/knowledge-explorer/hypotheses"),
        ("GET", "/api/v1/knowledge-explorer/programs"),
        ("GET", "/api/v1/knowledge-explorer/graph"),
        ("GET", "/api/v1/knowledge-explorer/contradictions"),
        ("GET", "/api/v1/knowledge-explorer/charts/confidence-trends"),
        ("GET", "/api/v1/knowledge-explorer/charts/knowledge-growth"),
        ("GET", "/api/v1/knowledge-explorer/charts/evidence-contribution"),
        ("GET", "/api/v1/knowledge-explorer/charts/validation-outcomes"),
        ("GET", "/api/v1/knowledge-explorer/charts/program-confidence"),
        ("GET", "/api/v1/knowledge-explorer/saved-views"),
        ("GET", "/api/v1/validations"),
        ("GET", "/api/v1/datasets"),
        ("GET", "/api/v1/reports"),
        ("GET", "/api/v1/research/hypotheses"),
        ("GET", "/api/v1/research/experiment-configs"),
        ("GET", "/api/v1/research/features"),
        ("GET", "/api/v1/research/parameters"),
        ("GET", "/api/v1/research/qualifications"),
        ("GET", "/api/v1/research/executions"),
        ("GET", "/api/v1/research/evidence-reviews"),
        ("GET", "/api/v1/research/validation-reviews"),
        ("GET", "/api/v1/research/reports"),
        ("GET", "/api/v1/research/activity"),
        ("GET", "/api/v1/dashboard/stats"),
        ("GET", "/api/v1/dashboard/research-progress"),
        ("GET", "/api/v1/dashboard/validation-status"),
        ("GET", "/api/v1/dashboard/evidence-summary"),
        ("GET", "/api/v1/dashboard/knowledge-growth"),
    ]

    @pytest.mark.parametrize("method,path", NO_501_ROUTES)
    def test_route_not_501(self, authed_client: TestClient, method: str, path: str) -> None:
        fn = getattr(authed_client, method.lower())
        r = fn(path)
        assert r.status_code != 501, (
            f"{method} {path} returned 501 – backend not wired: {r.text}"
        )
        # Must be a valid ApiResponse envelope
        body = r.json()
        assert "success" in body, f"No 'success' key in response for {path}: {body}"
        assert "meta" in body, f"No 'meta' key in response for {path}: {body}"

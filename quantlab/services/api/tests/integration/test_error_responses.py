"""Integration tests for structured error responses.

Verifies that the global error handlers produce correct ApiResponse envelopes
when real HTTP requests are made against the full application stack.

These tests complement test_error_handler.py (which uses an isolated mini-app)
by exercising the *production* app configuration.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


@pytest.mark.integration
class TestNotFoundResponses:
    """Verify 404 responses for unknown routes."""

    def test_unknown_route_returns_404(self, client: TestClient) -> None:
        response = client.get("/api/v1/does-not-exist")
        assert response.status_code == 404

    def test_unknown_route_body_success_false(self, client: TestClient) -> None:
        body = client.get("/api/v1/does-not-exist").json()
        assert body["success"] is False

    def test_unknown_route_body_has_error_envelope(self, client: TestClient) -> None:
        body = client.get("/api/v1/does-not-exist").json()
        assert "error" in body
        assert "code" in body["error"]
        assert "message" in body["error"]

    def test_unknown_route_has_meta_with_request_id(self, client: TestClient) -> None:
        body = client.get("/api/v1/does-not-exist").json()
        assert "meta" in body
        assert "request_id" in body["meta"]

    def test_unknown_route_x_request_id_header_present(
        self, client: TestClient
    ) -> None:
        response = client.get("/api/v1/does-not-exist")
        assert "x-request-id" in response.headers

    def test_custom_request_id_echoed_on_404(self, client: TestClient) -> None:
        rid = "404-echo-test"
        response = client.get(
            "/api/v1/does-not-exist", headers={"X-Request-ID": rid}
        )
        assert response.headers["x-request-id"] == rid

    def test_404_error_code_is_structured(self, client: TestClient) -> None:
        body = client.get("/api/v1/does-not-exist").json()
        # Error code must be a non-empty uppercase string
        code = body["error"]["code"]
        assert isinstance(code, str)
        assert len(code) > 0
        assert code == code.upper()

    def test_404_data_is_none(self, client: TestClient) -> None:
        body = client.get("/api/v1/does-not-exist").json()
        assert body["data"] is None


@pytest.mark.integration
class TestMethodNotAllowed:
    """Verify 405 responses when an incorrect HTTP method is used."""

    def test_post_to_health_returns_405(self, client: TestClient) -> None:
        # Health GET endpoint does not accept POST
        response = client.post("/api/v1/health", json={})
        assert response.status_code == 405

    def test_405_body_success_false(self, client: TestClient) -> None:
        body = client.post("/api/v1/health", json={}).json()
        assert body["success"] is False

    def test_405_body_has_error_code(self, client: TestClient) -> None:
        body = client.post("/api/v1/health", json={}).json()
        assert "error" in body
        assert "code" in body["error"]

    def test_405_x_request_id_present(self, client: TestClient) -> None:
        response = client.post("/api/v1/health", json={})
        assert "x-request-id" in response.headers


@pytest.mark.integration
class TestEnvelopeConsistencyAcrossRoutes:
    """Every error response must conform to the same ApiResponse envelope."""

    def _assert_error_envelope(self, body: dict) -> None:  # type: ignore[type-arg]
        assert body["success"] is False
        assert body["data"] is None
        assert "code" in body.get("error", {})
        assert "message" in body.get("error", {})
        assert "request_id" in body.get("meta", {})
        assert "timestamp" in body.get("meta", {})
        assert "version" in body.get("meta", {})

    def test_404_has_valid_envelope(self, client: TestClient) -> None:
        self._assert_error_envelope(
            client.get("/api/v1/nonexistent-path").json()
        )

    def test_405_has_valid_envelope(self, client: TestClient) -> None:
        self._assert_error_envelope(
            client.post("/api/v1/health", json={}).json()
        )

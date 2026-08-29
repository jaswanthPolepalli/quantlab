"""Integration tests for health check endpoints."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from fastapi.testclient import TestClient


@pytest.mark.integration
class TestHealthEndpoints:
    """Tests for /api/v1/health endpoints."""

    def test_health_returns_200(self, client: TestClient) -> None:
        response = client.get("/api/v1/health")
        assert response.status_code == 200

    def test_health_response_structure(self, client: TestClient) -> None:
        response = client.get("/api/v1/health")
        body = response.json()
        assert body["success"] is True
        assert body["data"]["status"] == "ok"
        assert "version" in body["data"]
        assert "timestamp" in body["data"]

    def test_health_has_meta(self, client: TestClient) -> None:
        response = client.get("/api/v1/health")
        body = response.json()
        assert "meta" in body
        assert "request_id" in body["meta"]
        assert "timestamp" in body["meta"]

    def test_readiness_returns_200(self, client: TestClient) -> None:
        response = client.get("/api/v1/health/ready")
        assert response.status_code == 200

    def test_readiness_response_structure(self, client: TestClient) -> None:
        response = client.get("/api/v1/health/ready")
        body = response.json()
        assert body["success"] is True
        assert body["data"]["status"] == "ready"

    def test_ping_returns_200(self, client: TestClient) -> None:
        response = client.get("/api/v1/health/ping")
        assert response.status_code == 200

    def test_ping_response(self, client: TestClient) -> None:
        response = client.get("/api/v1/health/ping")
        assert response.json() == {"ping": "pong"}

    def test_request_id_in_response_header(self, client: TestClient) -> None:
        response = client.get("/api/v1/health")
        assert "x-request-id" in response.headers

    def test_custom_request_id_is_echoed(self, client: TestClient) -> None:
        custom_id = "test-request-abc-123"
        response = client.get("/api/v1/health", headers={"X-Request-ID": custom_id})
        assert response.headers["x-request-id"] == custom_id

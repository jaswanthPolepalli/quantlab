"""Unit tests for global exception handler middleware.

Tests cover:
- HTTPException → structured ApiResponse (various status codes)
- RequestValidationError → 422 with field-level details
- Unhandled Exception → safe 500 with no traceback leakage
- request_id propagation through the error envelope
- error code mapping accuracy
"""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.exceptions import HTTPException, RequestValidationError
from fastapi.testclient import TestClient
from pydantic import ValidationError

from quantlab_api.middleware.error_handler import (
    _error_code_for_status,
    http_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)


# ── Helpers ────────────────────────────────────────────────────────────────────


def make_error_app() -> FastAPI:
    """Build a minimal FastAPI app with all error handlers registered.

    Uses routes that deliberately raise specific exceptions so that each
    handler code path is exercised through the full ASGI stack.
    """
    from fastapi.exceptions import HTTPException, RequestValidationError
    from quantlab_api.middleware.error_handler import (
        http_exception_handler,
        unhandled_exception_handler,
        validation_exception_handler,
    )
    from quantlab_api.middleware.request_id import RequestIDMiddleware
    from pydantic import BaseModel

    app = FastAPI()
    app.add_exception_handler(HTTPException, http_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, validation_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_exception_handler)
    app.add_middleware(RequestIDMiddleware)

    class _Item(BaseModel):
        name: str
        value: int

    @app.get("/raise-http/{code}")
    async def raise_http(code: int) -> dict[str, str]:
        raise HTTPException(status_code=code, detail=f"Deliberate {code}")

    @app.post("/validate-body")
    async def validate_body(item: _Item) -> dict[str, str]:
        return {"name": item.name}

    @app.get("/raise-unhandled")
    async def raise_unhandled() -> dict[str, str]:
        raise RuntimeError("This is a server bug – should not leak to client")

    @app.get("/raise-zero-division")
    async def raise_zero_division() -> dict[str, str]:
        _ = 1 / 0
        return {}  # pragma: no cover

    return app


@pytest.fixture(scope="module")
def error_client() -> TestClient:
    app = make_error_app()
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


# ── _error_code_for_status unit tests ─────────────────────────────────────────


@pytest.mark.unit
class TestErrorCodeMapping:
    """Unit tests for the status → error code mapping."""

    def test_400_maps_to_bad_request(self) -> None:
        assert _error_code_for_status(400) == "BAD_REQUEST"

    def test_401_maps_to_unauthorized(self) -> None:
        assert _error_code_for_status(401) == "UNAUTHORIZED"

    def test_403_maps_to_forbidden(self) -> None:
        assert _error_code_for_status(403) == "FORBIDDEN"

    def test_404_maps_to_not_found(self) -> None:
        assert _error_code_for_status(404) == "NOT_FOUND"

    def test_405_maps_to_method_not_allowed(self) -> None:
        assert _error_code_for_status(405) == "METHOD_NOT_ALLOWED"

    def test_409_maps_to_conflict(self) -> None:
        assert _error_code_for_status(409) == "CONFLICT"

    def test_422_maps_to_validation_error(self) -> None:
        assert _error_code_for_status(422) == "VALIDATION_ERROR"

    def test_429_maps_to_rate_limited(self) -> None:
        assert _error_code_for_status(429) == "RATE_LIMITED"

    def test_500_maps_to_internal_server_error(self) -> None:
        assert _error_code_for_status(500) == "INTERNAL_SERVER_ERROR"

    def test_503_maps_to_service_unavailable(self) -> None:
        assert _error_code_for_status(503) == "SERVICE_UNAVAILABLE"

    def test_504_maps_to_gateway_timeout(self) -> None:
        assert _error_code_for_status(504) == "GATEWAY_TIMEOUT"

    def test_unknown_status_falls_back_to_internal_server_error(self) -> None:
        assert _error_code_for_status(599) == "INTERNAL_SERVER_ERROR"
        assert _error_code_for_status(0) == "INTERNAL_SERVER_ERROR"


# ── HTTPException handler integration tests ───────────────────────────────────


@pytest.mark.unit
class TestHttpExceptionHandler:
    """Tests for http_exception_handler via a real ASGI stack."""

    def test_404_returns_404_status(self, error_client: TestClient) -> None:
        response = error_client.get("/raise-http/404")
        assert response.status_code == 404

    def test_404_body_has_success_false(self, error_client: TestClient) -> None:
        body = error_client.get("/raise-http/404").json()
        assert body["success"] is False

    def test_404_body_error_code_is_not_found(self, error_client: TestClient) -> None:
        body = error_client.get("/raise-http/404").json()
        assert body["error"]["code"] == "NOT_FOUND"

    def test_404_body_has_meta_with_request_id(self, error_client: TestClient) -> None:
        body = error_client.get("/raise-http/404").json()
        assert "meta" in body
        assert "request_id" in body["meta"]
        assert body["meta"]["request_id"] != ""

    def test_401_returns_unauthorized_code(self, error_client: TestClient) -> None:
        body = error_client.get("/raise-http/401").json()
        assert body["error"]["code"] == "UNAUTHORIZED"

    def test_403_returns_forbidden_code(self, error_client: TestClient) -> None:
        body = error_client.get("/raise-http/403").json()
        assert body["error"]["code"] == "FORBIDDEN"

    def test_500_http_returns_internal_server_error_code(self, error_client: TestClient) -> None:
        body = error_client.get("/raise-http/500").json()
        assert body["error"]["code"] == "INTERNAL_SERVER_ERROR"

    def test_custom_request_id_echoed_in_meta(self, error_client: TestClient) -> None:
        rid = "test-rid-abc-999"
        body = error_client.get(
            "/raise-http/404", headers={"X-Request-ID": rid}
        ).json()
        assert body["meta"]["request_id"] == rid

    def test_404_message_contains_deliberate_detail(self, error_client: TestClient) -> None:
        body = error_client.get("/raise-http/404").json()
        assert "Deliberate 404" in body["error"]["message"]

    def test_data_field_is_none_on_error(self, error_client: TestClient) -> None:
        body = error_client.get("/raise-http/404").json()
        assert body["data"] is None

    def test_x_request_id_header_present_on_error_response(
        self, error_client: TestClient
    ) -> None:
        response = error_client.get("/raise-http/404")
        assert "x-request-id" in response.headers


# ── RequestValidationError handler integration tests ──────────────────────────


@pytest.mark.unit
class TestValidationExceptionHandler:
    """Tests for validation_exception_handler via a real ASGI stack."""

    def _post_invalid(self, error_client: TestClient, body: dict) -> dict:  # type: ignore[type-arg]
        return error_client.post("/validate-body", json=body).json()

    def test_missing_field_returns_422(self, error_client: TestClient) -> None:
        response = error_client.post("/validate-body", json={})
        assert response.status_code == 422

    def test_missing_field_body_success_false(self, error_client: TestClient) -> None:
        body = self._post_invalid(error_client, {})
        assert body["success"] is False

    def test_missing_field_error_code_is_validation_error(
        self, error_client: TestClient
    ) -> None:
        body = self._post_invalid(error_client, {})
        assert body["error"]["code"] == "VALIDATION_ERROR"

    def test_missing_field_details_contains_fields(self, error_client: TestClient) -> None:
        body = self._post_invalid(error_client, {})
        details = body["error"]["details"]
        assert "fields" in details
        assert isinstance(details["fields"], list)
        assert len(details["fields"]) > 0

    def test_field_error_has_field_and_message_keys(
        self, error_client: TestClient
    ) -> None:
        body = self._post_invalid(error_client, {})
        field_error = body["error"]["details"]["fields"][0]
        assert "field" in field_error
        assert "message" in field_error
        assert "type" in field_error

    def test_wrong_type_returns_422(self, error_client: TestClient) -> None:
        response = error_client.post(
            "/validate-body", json={"name": "test", "value": "not-a-number"}
        )
        assert response.status_code == 422

    def test_meta_request_id_present_on_validation_error(
        self, error_client: TestClient
    ) -> None:
        body = self._post_invalid(error_client, {})
        assert body["meta"]["request_id"] != ""

    def test_custom_request_id_echoed_on_validation_error(
        self, error_client: TestClient
    ) -> None:
        rid = "val-rid-007"
        body = error_client.post(
            "/validate-body",
            json={},
            headers={"X-Request-ID": rid},
        ).json()
        assert body["meta"]["request_id"] == rid


# ── Unhandled exception handler integration tests ─────────────────────────────


@pytest.mark.unit
class TestUnhandledExceptionHandler:
    """Tests for unhandled_exception_handler via a real ASGI stack."""

    def test_unhandled_returns_500(self, error_client: TestClient) -> None:
        response = error_client.get("/raise-unhandled")
        assert response.status_code == 500

    def test_unhandled_body_success_false(self, error_client: TestClient) -> None:
        body = error_client.get("/raise-unhandled").json()
        assert body["success"] is False

    def test_unhandled_error_code_is_internal_server_error(
        self, error_client: TestClient
    ) -> None:
        body = error_client.get("/raise-unhandled").json()
        assert body["error"]["code"] == "INTERNAL_SERVER_ERROR"

    def test_unhandled_message_does_not_leak_internal_detail(
        self, error_client: TestClient
    ) -> None:
        """Internal exception detail must NOT appear in the 500 response."""
        body = error_client.get("/raise-unhandled").json()
        # The RuntimeError message "This is a server bug" must not leak
        assert "server bug" not in body["error"]["message"]
        assert "RuntimeError" not in body["error"]["message"]
        # details may be None or an empty string — neither should contain a traceback
        details = body["error"].get("details") or ""
        assert "traceback" not in str(details).lower()

    def test_unhandled_message_is_generic_safe_string(
        self, error_client: TestClient
    ) -> None:
        body = error_client.get("/raise-unhandled").json()
        message = body["error"]["message"].lower()
        assert "unexpected" in message or "server error" in message

    def test_unhandled_data_field_is_none(self, error_client: TestClient) -> None:
        body = error_client.get("/raise-unhandled").json()
        assert body["data"] is None

    def test_unhandled_meta_request_id_present(self, error_client: TestClient) -> None:
        body = error_client.get("/raise-unhandled").json()
        assert body["meta"]["request_id"] != ""

    def test_zero_division_returns_500(self, error_client: TestClient) -> None:
        response = error_client.get("/raise-zero-division")
        assert response.status_code == 500

    def test_zero_division_does_not_leak_detail(self, error_client: TestClient) -> None:
        body = error_client.get("/raise-zero-division").json()
        assert "ZeroDivisionError" not in body["error"]["message"]
        assert "division by zero" not in body["error"]["message"]

    def test_custom_request_id_echoed_on_500(self, error_client: TestClient) -> None:
        rid = "crash-rid-42"
        body = error_client.get(
            "/raise-unhandled", headers={"X-Request-ID": rid}
        ).json()
        assert body["meta"]["request_id"] == rid

    def test_x_request_id_present_in_response_meta_on_500(self, error_client: TestClient) -> None:
        """Request ID must appear in the response body meta on 500 errors.

        Note: The X-Request-ID response *header* may not be injected by
        RequestIDMiddleware when an unhandled exception occurs in Starlette's
        BaseHTTPMiddleware because the exception path can bypass the middleware
        response phase. The request_id is always present in the ApiResponse
        envelope meta, which is the authoritative source for tracing.
        """
        body = error_client.get("/raise-unhandled").json()
        assert body["meta"]["request_id"] != ""
        assert len(body["meta"]["request_id"]) > 0


# ── Envelope structure contract ───────────────────────────────────────────────


@pytest.mark.unit
class TestErrorEnvelopeContract:
    """Verify the ApiResponse envelope structure is consistent across all error types."""

    def _assert_envelope(self, body: dict) -> None:  # type: ignore[type-arg]
        assert "success" in body
        assert "data" in body
        assert "error" in body
        assert "meta" in body
        assert body["success"] is False
        assert body["data"] is None
        assert "code" in body["error"]
        assert "message" in body["error"]
        assert "request_id" in body["meta"]
        assert "timestamp" in body["meta"]
        assert "version" in body["meta"]

    def test_404_has_valid_envelope(self, error_client: TestClient) -> None:
        self._assert_envelope(error_client.get("/raise-http/404").json())

    def test_422_has_valid_envelope(self, error_client: TestClient) -> None:
        self._assert_envelope(error_client.post("/validate-body", json={}).json())

    def test_500_has_valid_envelope(self, error_client: TestClient) -> None:
        self._assert_envelope(error_client.get("/raise-unhandled").json())

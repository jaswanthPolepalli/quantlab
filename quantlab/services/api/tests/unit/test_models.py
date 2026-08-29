"""Unit tests for common Pydantic models."""

from __future__ import annotations

import pytest

from quantlab_api.models.common import ApiError, ApiMeta, ApiResponse


@pytest.mark.unit
class TestApiResponse:
    """Tests for ApiResponse model."""

    def test_ok_factory(self) -> None:
        response = ApiResponse.ok({"key": "value"})
        assert response.success is True
        assert response.data == {"key": "value"}
        assert response.error is None

    def test_fail_factory(self) -> None:
        response = ApiResponse.fail("NOT_FOUND", "Resource not found")
        assert response.success is False
        assert response.data is None
        assert response.error is not None
        assert response.error.code == "NOT_FOUND"
        assert response.error.message == "Resource not found"

    def test_meta_is_auto_generated(self) -> None:
        response = ApiResponse.ok("data")
        assert response.meta is not None
        assert response.meta.request_id is not None
        assert response.meta.timestamp is not None

    def test_api_error_model(self) -> None:
        error = ApiError(code="INTERNAL", message="Server error")
        assert error.code == "INTERNAL"
        assert error.details is None

    def test_api_meta_version(self) -> None:
        meta = ApiMeta()
        assert meta.version == "0.1.0"

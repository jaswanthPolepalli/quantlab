"""Pytest configuration and shared fixtures."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from quantlab_api.core.config import Settings, get_settings


@pytest.fixture(scope="session")
def test_settings() -> Settings:
    """Return test-specific settings."""
    return Settings(
        environment="development",
        debug=True,
        log_level="error",
    )


@pytest.fixture(scope="session")
def app(test_settings: Settings):  # type: ignore[no-untyped-def]
    """Create the test application instance."""
    from quantlab_api.app import create_app as _create_app

    get_settings.cache_clear()
    _app = _create_app()
    _app.dependency_overrides[get_settings] = lambda: test_settings
    return _app


@pytest.fixture(scope="session")
def client(app) -> TestClient:  # type: ignore[no-untyped-def]
    """Return a synchronous test client."""
    with TestClient(app, raise_server_exceptions=True) as c:
        yield c

"""Strongly-typed security settings for the QuantLab API.

All settings are loaded from environment variables with the prefix
``QUANTLAB_SECURITY_`` (or ``QUANTLAB_`` for the legacy root prefix).

Example ``.env`` excerpt::

    QUANTLAB_SECURITY_ENABLED=true
    QUANTLAB_SECURITY_HEADERS_ENABLED=true
    QUANTLAB_HSTS_ENABLED=true
    QUANTLAB_ALLOWED_ORIGINS=https://app.quantlab.io,https://www.quantlab.io
    QUANTLAB_ALLOWED_METHODS=GET,POST,PUT,PATCH,DELETE,OPTIONS
    QUANTLAB_ALLOWED_HEADERS=Authorization,Content-Type,X-Request-ID
    QUANTLAB_TRUSTED_HOSTS=app.quantlab.io,www.quantlab.io
    QUANTLAB_CSP_POLICY=default-src 'self'
"""

from __future__ import annotations

from functools import lru_cache
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from quantlab_api.security.headers import COEP_REQUIRE_CORP, COEP_UNSAFE_NONE


def _split_csv(v: str | list[str]) -> list[str]:
    """Normalise a comma-separated string or list to a clean list."""
    if isinstance(v, str):
        return [item.strip() for item in v.split(",") if item.strip()]
    return [item.strip() for item in v if item.strip()]


class SecuritySettings(BaseSettings):
    """Security-specific settings.

    Loaded from environment variables with prefix ``QUANTLAB_``.

    Attributes
    ----------
    security_enabled:
        Master switch.  When ``False``, **all** security middleware is bypassed.
        **Never disable in production.**
    allowed_origins:
        Exhaustive list of permitted CORS origins.  Wildcard ``*`` is rejected.
        Defaults to localhost only.
    allowed_methods:
        HTTP methods permitted in CORS requests.
    allowed_headers:
        HTTP request headers permitted in CORS requests.
    allow_credentials:
        Whether to allow ``withCredentials`` / ``Cookie`` in CORS requests.
        Requires that ``allowed_origins`` contains explicit origins (not ``*``).
    cors_max_age:
        Pre-flight cache lifetime in seconds (``Access-Control-Max-Age``).
    trusted_hosts:
        Hostnames the ``TrustedHostMiddleware`` will accept.  Empty list
        disables host filtering (not recommended for production).
    csp_policy:
        Full ``Content-Security-Policy`` header value.
    hsts_enabled:
        Whether to emit ``Strict-Transport-Security``.  Disable when the
        reverse proxy terminates TLS and sets HSTS upstream.
    security_headers_enabled:
        Whether to emit the full security header set.  Independent of
        ``security_enabled`` so headers can be disabled while CORS/trusted-host
        remain active.
    coep_policy:
        ``Cross-Origin-Embedder-Policy`` value.  Use ``require-corp`` (default)
        for full isolation or ``unsafe-none`` when embedding third-party content.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="QUANTLAB_",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Master switch ──────────────────────────────────────────────────────────
    security_enabled: bool = True

    # ── CORS ──────────────────────────────────────────────────────────────────
    allowed_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    allowed_methods: list[str] = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"]
    allowed_headers: list[str] = [
        "Authorization",
        "Content-Type",
        "X-Request-ID",
        "X-API-Key",
        "Accept",
        "Origin",
    ]
    allow_credentials: bool = True
    cors_max_age: Annotated[int, Field(ge=0, le=86400)] = 600

    # ── Trusted hosts ──────────────────────────────────────────────────────────
    trusted_hosts: list[str] = ["localhost", "127.0.0.1", "testserver"]

    # ── Content Security Policy ────────────────────────────────────────────────
    csp_policy: str = "default-src 'self'"

    # ── HSTS ──────────────────────────────────────────────────────────────────
    hsts_enabled: bool = True

    # ── Header bundle ──────────────────────────────────────────────────────────
    security_headers_enabled: bool = True

    # ── COEP (configurable) ────────────────────────────────────────────────────
    coep_policy: str = COEP_REQUIRE_CORP

    # ── Validators ────────────────────────────────────────────────────────────

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def parse_allowed_origins(cls, v: str | list[str]) -> list[str]:
        """Parse and validate CORS origins – reject wildcard ``*``."""
        origins = _split_csv(v)
        for origin in origins:
            if origin == "*":
                raise ValueError(
                    "Wildcard '*' is not permitted in allowed_origins. "
                    "Specify explicit origins."
                )
        return origins

    @field_validator("allowed_methods", mode="before")
    @classmethod
    def parse_allowed_methods(cls, v: str | list[str]) -> list[str]:
        return _split_csv(v)

    @field_validator("allowed_headers", mode="before")
    @classmethod
    def parse_allowed_headers(cls, v: str | list[str]) -> list[str]:
        return _split_csv(v)

    @field_validator("trusted_hosts", mode="before")
    @classmethod
    def parse_trusted_hosts(cls, v: str | list[str]) -> list[str]:
        return _split_csv(v)

    @field_validator("coep_policy", mode="before")
    @classmethod
    def validate_coep_policy(cls, v: str) -> str:
        allowed = {COEP_REQUIRE_CORP, COEP_UNSAFE_NONE, "credentialless"}
        if v not in allowed:
            raise ValueError(f"coep_policy must be one of {allowed}, got {v!r}")
        return v


@lru_cache(maxsize=1)
def get_security_settings() -> SecuritySettings:
    """Return a cached :class:`SecuritySettings` instance."""
    return SecuritySettings()

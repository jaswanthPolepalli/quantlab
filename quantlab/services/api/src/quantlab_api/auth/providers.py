"""Authentication providers – API key and bearer-token abstractions.

Architecture
------------
:class:`AuthProviderBase`
    Abstract protocol every provider must implement.

:class:`ApiKeyProvider`
    Validates ``X-API-Key`` header against keys stored in ``Settings``.
    Keys are stored *hashed* in config (SHA-256 hex).  The provider hashes
    the incoming value before comparison so the raw key never touches memory
    beyond the header read.

:class:`BearerTokenProvider`
    Abstract bearer-token adapter.  The default implementation is an
    opaque-token validator that looks up tokens in Settings.  This class is
    intentionally thin so it can be swapped for JWT, PAT, or any other
    token mechanism without touching middleware.

:class:`CompositeProvider`
    Tries each registered provider in order and returns the first success.
    Raises :class:`~quantlab_api.auth.exceptions.MissingCredentialError`
    when no credential is present at all.

Secrets policy
--------------
- Raw API keys and bearer tokens are **never** logged.
- SHA-256 hashes of the key value are used for dictionary lookups.
- Only the opaque ``token_id`` (a UUID) is stored post-validation.
"""

from __future__ import annotations

import hashlib
import logging
from abc import ABC, abstractmethod
from datetime import UTC, datetime
from typing import Any

from starlette.requests import Request

from quantlab_api.auth.exceptions import (
    InvalidCredentialError,
    MissingCredentialError,
)
from quantlab_api.auth.models import (
    AuthProvider,
    CurrentUser,
    Role,
    TokenCredential,
)

logger = logging.getLogger(__name__)

# ── Header constants ──────────────────────────────────────────────────────────

_API_KEY_HEADER = "X-API-Key"
_AUTHORIZATION_HEADER = "Authorization"
_BEARER_PREFIX = "Bearer "


# ── Hash helper (no secrets in logs) ─────────────────────────────────────────


def _sha256_hex(value: str) -> str:
    """Return the SHA-256 hex digest of *value* (UTF-8 encoded)."""
    return hashlib.sha256(value.encode()).hexdigest()


def _masked(value: str, keep: int = 4) -> str:
    """Return a masked version of *value* safe for logging (first N chars + ****)."""
    if len(value) <= keep:
        return "****"
    return value[:keep] + "****"


# ── Abstract base ─────────────────────────────────────────────────────────────


class AuthProviderBase(ABC):
    """Contract every authentication provider must satisfy."""

    @abstractmethod
    def can_handle(self, request: Request) -> bool:
        """Return True when this provider recognises a credential in *request*."""
        ...

    @abstractmethod
    def authenticate(self, request: Request) -> CurrentUser:
        """Validate the credential and return a :class:`~quantlab_api.auth.models.CurrentUser`.

        Raises
        ------
        MissingCredentialError
            When no credential is present.
        InvalidCredentialError
            When the credential is present but invalid.
        ExpiredCredentialError
            When the credential has expired.
        """
        ...


# ── API Key provider ──────────────────────────────────────────────────────────


class ApiKeyProvider(AuthProviderBase):
    """Validates ``X-API-Key`` header against a pre-configured key store.

    The key store is a mapping of ``SHA-256(raw_key) → ApiKeyEntry`` where
    ``ApiKeyEntry`` contains identity information.  Raw keys never appear in
    logs or stored data.

    Parameters
    ----------
    key_store:
        Mapping of ``sha256_hex(raw_key) → dict`` with keys:
        ``user_id``, ``username``, ``role`` (Role value), and optional
        ``permissions`` (list[str]) and ``metadata`` (dict).
    """

    def __init__(self, key_store: dict[str, dict[str, Any]]) -> None:
        self._key_store = key_store

    def can_handle(self, request: Request) -> bool:
        return _API_KEY_HEADER in request.headers

    def authenticate(self, request: Request) -> CurrentUser:
        raw_key = request.headers.get(_API_KEY_HEADER, "")
        if not raw_key:
            raise MissingCredentialError()

        key_hash = _sha256_hex(raw_key)
        entry = self._key_store.get(key_hash)

        if entry is None:
            logger.warning(
                "API key authentication failed — key prefix: %s",
                _masked(raw_key),
            )
            raise InvalidCredentialError("The API key is not recognised.")

        role = Role(entry["role"])
        credential = TokenCredential(
            provider=AuthProvider.API_KEY,
            metadata={"key_hash_prefix": key_hash[:8]},
        )

        user = CurrentUser.from_credential(
            user_id=entry["user_id"],
            username=entry["username"],
            role=role,
            credential=credential,
            metadata=entry.get("metadata", {}),
        )
        logger.info(
            "API key authenticated — user_id=%s role=%s",
            user.user_id,
            user.role,
        )
        return user


# ── Bearer token provider ─────────────────────────────────────────────────────


class BearerTokenProvider(AuthProviderBase):
    """Abstract bearer-token validator.

    Extracts the token from the ``Authorization: Bearer <token>`` header
    and delegates validation to :meth:`validate_token`.  Subclasses
    override :meth:`validate_token` to implement JWT, PAT, or other schemes
    without touching the extraction logic.

    Parameters
    ----------
    token_store:
        Mapping of ``sha256_hex(raw_token) → dict`` with the same schema
        as the API key store.  Used by the default implementation.
        Sub-classes may ignore this.
    """

    def __init__(self, token_store: dict[str, dict[str, Any]]) -> None:
        self._token_store = token_store

    def can_handle(self, request: Request) -> bool:
        auth = request.headers.get(_AUTHORIZATION_HEADER, "")
        return auth.startswith(_BEARER_PREFIX)

    def authenticate(self, request: Request) -> CurrentUser:
        auth_header = request.headers.get(_AUTHORIZATION_HEADER, "")
        if not auth_header.startswith(_BEARER_PREFIX):
            raise MissingCredentialError("Authorization header with Bearer scheme is required.")

        raw_token = auth_header[len(_BEARER_PREFIX):]
        if not raw_token:
            raise InvalidCredentialError("Bearer token value must not be empty.")

        return self.validate_token(raw_token)

    def validate_token(self, raw_token: str) -> CurrentUser:
        """Validate *raw_token* and return the associated identity.

        Override this method in subclasses for custom validation logic
        (e.g. JWT verification, PAT lookup, etc.).

        Parameters
        ----------
        raw_token:
            The raw token string extracted from the Authorization header.
            **Do not log this value.**

        Raises
        ------
        InvalidCredentialError
            When the token is not recognised.
        ExpiredCredentialError
            When the token has passed its expiry.
        """
        token_hash = _sha256_hex(raw_token)
        entry = self._token_store.get(token_hash)

        if entry is None:
            logger.warning(
                "Bearer token authentication failed — token prefix: %s",
                _masked(raw_token),
            )
            raise InvalidCredentialError("The bearer token is not recognised.")

        # Check expiry if present in entry
        expires_at_raw: str | None = entry.get("expires_at")
        expires_at: datetime | None = None
        if expires_at_raw:
            from datetime import datetime as dt

            expires_at = dt.fromisoformat(expires_at_raw)
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=UTC)

        credential = TokenCredential(
            provider=AuthProvider.BEARER_TOKEN,
            expires_at=expires_at,
            metadata={"token_hash_prefix": token_hash[:8]},
        )

        if credential.is_expired:
            from quantlab_api.auth.exceptions import ExpiredCredentialError

            raise ExpiredCredentialError()

        role = Role(entry["role"])
        user = CurrentUser.from_credential(
            user_id=entry["user_id"],
            username=entry["username"],
            role=role,
            credential=credential,
            metadata=entry.get("metadata", {}),
        )
        logger.info(
            "Bearer token authenticated — user_id=%s role=%s",
            user.user_id,
            user.role,
        )
        return user


# ── Composite provider ────────────────────────────────────────────────────────


class CompositeProvider(AuthProviderBase):
    """Tries each registered provider in order; returns the first success.

    If no provider recognises the request a
    :class:`~quantlab_api.auth.exceptions.MissingCredentialError` is raised.
    If a provider recognises the request but authentication fails, that
    exception propagates immediately (no further providers are tried).
    """

    def __init__(self, *providers: AuthProviderBase) -> None:
        self._providers = list(providers)

    def can_handle(self, request: Request) -> bool:
        return any(p.can_handle(request) for p in self._providers)

    def authenticate(self, request: Request) -> CurrentUser:
        for provider in self._providers:
            if provider.can_handle(request):
                return provider.authenticate(request)
        raise MissingCredentialError()


# ── Provider factory ──────────────────────────────────────────────────────────


def build_provider_from_settings(settings: Any) -> AuthProviderBase:
    """Construct the appropriate provider from application settings.

    Reads ``settings.auth_api_keys`` and ``settings.auth_token_store``
    (both ``dict[str, dict]`` keyed by SHA-256 hash of the credential).
    Falls back to empty stores when the attributes are absent (useful in
    test environments where auth is disabled).

    Parameters
    ----------
    settings:
        Any object exposing optional ``auth_api_keys`` and
        ``auth_token_store`` attributes (typically :class:`Settings`).
    """
    api_keys: dict[str, dict[str, Any]] = getattr(settings, "auth_api_keys", {}) or {}
    token_store: dict[str, dict[str, Any]] = getattr(settings, "auth_token_store", {}) or {}

    return CompositeProvider(
        ApiKeyProvider(api_keys),
        BearerTokenProvider(token_store),
    )

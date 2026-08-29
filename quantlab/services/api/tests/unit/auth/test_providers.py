"""Unit tests for authentication providers.

Covers:
- _sha256_hex helper
- _masked helper
- ApiKeyProvider: valid key, missing key, unknown key
- BearerTokenProvider: valid token, missing header, invalid token, expired token
- CompositeProvider: first provider wins, falls back, raises when no match
- build_provider_from_settings factory
"""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock

import pytest
from starlette.testclient import TestClient

from quantlab_api.auth.exceptions import (
    ExpiredCredentialError,
    InvalidCredentialError,
    MissingCredentialError,
)
from quantlab_api.auth.models import AuthProvider, Permission, Role
from quantlab_api.auth.providers import (
    ApiKeyProvider,
    BearerTokenProvider,
    CompositeProvider,
    _masked,
    _sha256_hex,
    build_provider_from_settings,
)


# ── Helpers ───────────────────────────────────────────────────────────────────


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def _make_request(headers: dict[str, str]) -> MagicMock:
    """Return a mock Starlette Request with the given headers."""
    req = MagicMock()
    req.headers = headers
    return req


# ── _sha256_hex ───────────────────────────────────────────────────────────────


@pytest.mark.unit
class TestSha256Hex:
    def test_returns_64_char_hex_string(self) -> None:
        result = _sha256_hex("secret")
        assert len(result) == 64
        assert all(c in "0123456789abcdef" for c in result)

    def test_deterministic(self) -> None:
        assert _sha256_hex("abc") == _sha256_hex("abc")

    def test_different_inputs_different_outputs(self) -> None:
        assert _sha256_hex("abc") != _sha256_hex("def")


# ── _masked ───────────────────────────────────────────────────────────────────


@pytest.mark.unit
class TestMasked:
    def test_short_value_is_fully_masked(self) -> None:
        assert _masked("ab") == "****"

    def test_long_value_shows_prefix_and_mask(self) -> None:
        result = _masked("abcdefghij", keep=4)
        assert result.startswith("abcd")
        assert result.endswith("****")

    def test_exactly_keep_chars_is_fully_masked(self) -> None:
        assert _masked("abcd", keep=4) == "****"


# ── ApiKeyProvider ────────────────────────────────────────────────────────────


@pytest.mark.unit
class TestApiKeyProvider:
    RAW_KEY = "test-api-key-secret"

    @pytest.fixture()
    def key_store(self) -> dict:
        return {
            _hash(self.RAW_KEY): {
                "user_id": "usr-001",
                "username": "alice",
                "role": Role.RESEARCHER.value,
                "metadata": {"label": "alice-key"},
            }
        }

    @pytest.fixture()
    def provider(self, key_store: dict) -> ApiKeyProvider:
        return ApiKeyProvider(key_store)

    def test_can_handle_with_api_key_header(self, provider: ApiKeyProvider) -> None:
        req = _make_request({"X-API-Key": self.RAW_KEY})
        assert provider.can_handle(req) is True

    def test_cannot_handle_without_api_key_header(self, provider: ApiKeyProvider) -> None:
        req = _make_request({})
        assert provider.can_handle(req) is False

    def test_valid_key_returns_current_user(self, provider: ApiKeyProvider) -> None:
        req = _make_request({"X-API-Key": self.RAW_KEY})
        user = provider.authenticate(req)
        assert user.user_id == "usr-001"
        assert user.username == "alice"
        assert user.role == Role.RESEARCHER
        assert user.provider == AuthProvider.API_KEY

    def test_valid_key_grants_researcher_permissions(
        self, provider: ApiKeyProvider
    ) -> None:
        req = _make_request({"X-API-Key": self.RAW_KEY})
        user = provider.authenticate(req)
        assert Permission.EXPERIMENTS_READ in user.permissions
        assert Permission.EXPERIMENTS_WRITE in user.permissions
        assert Permission.EXPERIMENTS_DELETE not in user.permissions

    def test_empty_key_raises_missing_credential(self, provider: ApiKeyProvider) -> None:
        req = _make_request({"X-API-Key": ""})
        with pytest.raises(MissingCredentialError):
            provider.authenticate(req)

    def test_unknown_key_raises_invalid_credential(self, provider: ApiKeyProvider) -> None:
        req = _make_request({"X-API-Key": "completely-wrong-key"})
        with pytest.raises(InvalidCredentialError):
            provider.authenticate(req)

    def test_metadata_propagated_to_user(self, provider: ApiKeyProvider) -> None:
        req = _make_request({"X-API-Key": self.RAW_KEY})
        user = provider.authenticate(req)
        assert user.metadata == {"label": "alice-key"}


# ── BearerTokenProvider ───────────────────────────────────────────────────────


@pytest.mark.unit
class TestBearerTokenProvider:
    RAW_TOKEN = "valid-bearer-token-xyz"

    @pytest.fixture()
    def token_store(self) -> dict:
        return {
            _hash(self.RAW_TOKEN): {
                "user_id": "usr-002",
                "username": "bob",
                "role": Role.REVIEWER.value,
            }
        }

    @pytest.fixture()
    def expired_token_store(self) -> dict:
        past = (datetime.now(UTC) - timedelta(hours=1)).isoformat()
        return {
            _hash(self.RAW_TOKEN): {
                "user_id": "usr-002",
                "username": "bob",
                "role": Role.REVIEWER.value,
                "expires_at": past,
            }
        }

    @pytest.fixture()
    def provider(self, token_store: dict) -> BearerTokenProvider:
        return BearerTokenProvider(token_store)

    @pytest.fixture()
    def expired_provider(self, expired_token_store: dict) -> BearerTokenProvider:
        return BearerTokenProvider(expired_token_store)

    def test_can_handle_bearer_header(self, provider: BearerTokenProvider) -> None:
        req = _make_request({"Authorization": f"Bearer {self.RAW_TOKEN}"})
        assert provider.can_handle(req) is True

    def test_cannot_handle_without_auth_header(self, provider: BearerTokenProvider) -> None:
        req = _make_request({})
        assert provider.can_handle(req) is False

    def test_cannot_handle_basic_auth_header(self, provider: BearerTokenProvider) -> None:
        req = _make_request({"Authorization": "Basic dXNlcjpwYXNz"})
        assert provider.can_handle(req) is False

    def test_valid_token_returns_current_user(self, provider: BearerTokenProvider) -> None:
        req = _make_request({"Authorization": f"Bearer {self.RAW_TOKEN}"})
        user = provider.authenticate(req)
        assert user.user_id == "usr-002"
        assert user.role == Role.REVIEWER
        assert user.provider == AuthProvider.BEARER_TOKEN

    def test_missing_auth_header_raises_missing_credential(
        self, provider: BearerTokenProvider
    ) -> None:
        req = _make_request({})
        with pytest.raises(MissingCredentialError):
            provider.authenticate(req)

    def test_empty_token_value_raises_invalid_credential(
        self, provider: BearerTokenProvider
    ) -> None:
        req = _make_request({"Authorization": "Bearer "})
        with pytest.raises(InvalidCredentialError):
            provider.authenticate(req)

    def test_unknown_token_raises_invalid_credential(
        self, provider: BearerTokenProvider
    ) -> None:
        req = _make_request({"Authorization": "Bearer wrong-token"})
        with pytest.raises(InvalidCredentialError):
            provider.authenticate(req)

    def test_expired_token_raises_expired_credential(
        self, expired_provider: BearerTokenProvider
    ) -> None:
        req = _make_request({"Authorization": f"Bearer {self.RAW_TOKEN}"})
        with pytest.raises(ExpiredCredentialError):
            expired_provider.authenticate(req)

    def test_valid_token_has_reviewer_permissions(
        self, provider: BearerTokenProvider
    ) -> None:
        req = _make_request({"Authorization": f"Bearer {self.RAW_TOKEN}"})
        user = provider.authenticate(req)
        assert Permission.EXPERIMENTS_DELETE in user.permissions

    def test_bearer_non_expiring_token_is_not_expired(
        self, provider: BearerTokenProvider
    ) -> None:
        req = _make_request({"Authorization": f"Bearer {self.RAW_TOKEN}"})
        user = provider.authenticate(req)
        assert not user.credential.is_expired

    def test_future_expiry_token_is_not_expired(self) -> None:
        future = (datetime.now(UTC) + timedelta(hours=1)).isoformat()
        store = {
            _hash(self.RAW_TOKEN): {
                "user_id": "u",
                "username": "u",
                "role": Role.READ_ONLY.value,
                "expires_at": future,
            }
        }
        provider = BearerTokenProvider(store)
        req = _make_request({"Authorization": f"Bearer {self.RAW_TOKEN}"})
        user = provider.authenticate(req)
        assert not user.credential.is_expired


# ── CompositeProvider ─────────────────────────────────────────────────────────


@pytest.mark.unit
class TestCompositeProvider:
    RAW_KEY = "composite-api-key"
    RAW_TOKEN = "composite-bearer-token"

    @pytest.fixture()
    def api_key_provider(self) -> ApiKeyProvider:
        return ApiKeyProvider(
            {
                _hash(self.RAW_KEY): {
                    "user_id": "usr-k",
                    "username": "key-user",
                    "role": Role.RESEARCHER.value,
                }
            }
        )

    @pytest.fixture()
    def bearer_provider(self) -> BearerTokenProvider:
        return BearerTokenProvider(
            {
                _hash(self.RAW_TOKEN): {
                    "user_id": "usr-t",
                    "username": "token-user",
                    "role": Role.REVIEWER.value,
                }
            }
        )

    @pytest.fixture()
    def composite(
        self, api_key_provider: ApiKeyProvider, bearer_provider: BearerTokenProvider
    ) -> CompositeProvider:
        return CompositeProvider(api_key_provider, bearer_provider)

    def test_can_handle_when_any_provider_handles(
        self, composite: CompositeProvider
    ) -> None:
        req = _make_request({"X-API-Key": self.RAW_KEY})
        assert composite.can_handle(req) is True

    def test_cannot_handle_empty_request(self, composite: CompositeProvider) -> None:
        req = _make_request({})
        assert composite.can_handle(req) is False

    def test_api_key_wins_over_bearer(self, composite: CompositeProvider) -> None:
        req = _make_request(
            {
                "X-API-Key": self.RAW_KEY,
                "Authorization": f"Bearer {self.RAW_TOKEN}",
            }
        )
        user = composite.authenticate(req)
        assert user.user_id == "usr-k"

    def test_falls_back_to_bearer_when_no_api_key(
        self, composite: CompositeProvider
    ) -> None:
        req = _make_request({"Authorization": f"Bearer {self.RAW_TOKEN}"})
        user = composite.authenticate(req)
        assert user.user_id == "usr-t"

    def test_raises_missing_credential_when_no_headers(
        self, composite: CompositeProvider
    ) -> None:
        req = _make_request({})
        with pytest.raises(MissingCredentialError):
            composite.authenticate(req)

    def test_invalid_api_key_propagates(self, composite: CompositeProvider) -> None:
        req = _make_request({"X-API-Key": "bad-key"})
        with pytest.raises(InvalidCredentialError):
            composite.authenticate(req)


# ── build_provider_from_settings ──────────────────────────────────────────────


@pytest.mark.unit
class TestBuildProviderFromSettings:
    def test_returns_composite_provider(self) -> None:
        settings = MagicMock()
        settings.auth_api_keys = {}
        settings.auth_token_store = {}
        provider = build_provider_from_settings(settings)
        assert isinstance(provider, CompositeProvider)

    def test_works_with_no_auth_attributes(self) -> None:
        settings = MagicMock(spec=[])  # no attributes at all
        provider = build_provider_from_settings(settings)
        assert isinstance(provider, CompositeProvider)

    def test_valid_key_in_settings_authenticates(self) -> None:
        raw_key = "settings-key-123"
        settings = MagicMock()
        settings.auth_api_keys = {
            _hash(raw_key): {
                "user_id": "u",
                "username": "u",
                "role": Role.READ_ONLY.value,
            }
        }
        settings.auth_token_store = {}
        provider = build_provider_from_settings(settings)
        req = _make_request({"X-API-Key": raw_key})
        user = provider.authenticate(req)
        assert user.user_id == "u"

"""Unit tests for auth FastAPI dependency-injection helpers.

Tests exercise the dependency functions by calling them directly with
mock AuthContext instances, bypassing the full ASGI stack.  ASGI-level
integration is covered in test_auth_middleware.py.

Covers:
- get_auth_context: missing state raises MissingCredentialError
- get_current_user: anonymous context raises MissingCredentialError
- get_optional_user: anonymous context returns None
- require_role: insufficient role raises InsufficientRoleError
- require_role: sufficient role passes through
- require_permission: missing permission raises InsufficientPermissionsError
- require_any_permission / require_all_permissions guards
"""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from quantlab_api.auth.dependencies import (
    get_auth_context,
    get_current_user,
    get_optional_user,
    require_all_permissions,
    require_any_permission,
    require_permission,
    require_role,
)
from fastapi import HTTPException

from quantlab_api.auth.exceptions import (
    InsufficientPermissionsError,
    InsufficientRoleError,
    MissingCredentialError,
)
from quantlab_api.auth.models import (
    AuthContext,
    AuthProvider,
    CurrentUser,
    Permission,
    Role,
    TokenCredential,
)


# ── Fixtures ──────────────────────────────────────────────────────────────────


def _make_user(role: Role) -> CurrentUser:
    cred = TokenCredential(provider=AuthProvider.API_KEY)
    return CurrentUser.from_credential(
        user_id="u", username="u", role=role, credential=cred
    )


def _make_request_with_ctx(ctx: AuthContext | None) -> MagicMock:
    req = MagicMock()
    if ctx is not None:
        req.state.auth_context = ctx
    else:
        del req.state.auth_context  # triggers AttributeError → getattr fallback
        req.state = MagicMock(spec=[])  # no auth_context attribute
    return req


# ── get_auth_context ──────────────────────────────────────────────────────────


@pytest.mark.unit
class TestGetAuthContext:
    def test_returns_context_when_present(self) -> None:
        ctx = AuthContext(authenticated=False)
        req = MagicMock()
        req.state.auth_context = ctx
        result = get_auth_context(req)
        assert result is ctx

    def test_raises_missing_credential_when_no_state_attr(self) -> None:
        req = _make_request_with_ctx(None)
        with pytest.raises(MissingCredentialError):
            get_auth_context(req)


# ── get_current_user ──────────────────────────────────────────────────────────


@pytest.mark.unit
class TestGetCurrentUser:
    def test_returns_user_when_authenticated(self) -> None:
        user = _make_user(Role.RESEARCHER)
        ctx = AuthContext(authenticated=True, user=user, provider=AuthProvider.API_KEY)
        result = get_current_user(ctx)
        assert result is user

    def test_raises_when_anonymous_context(self) -> None:
        ctx = AuthContext(authenticated=False)
        # get_current_user now raises HTTPException(401) so FastAPI handles it correctly
        with pytest.raises(HTTPException) as exc_info:
            get_current_user(ctx)
        assert exc_info.value.status_code == 401

    def test_raises_when_authenticated_but_no_user(self) -> None:
        ctx = AuthContext(authenticated=True, user=None)
        # get_current_user now raises HTTPException(401) so FastAPI handles it correctly
        with pytest.raises(HTTPException) as exc_info:
            get_current_user(ctx)
        assert exc_info.value.status_code == 401


# ── get_optional_user ─────────────────────────────────────────────────────────


@pytest.mark.unit
class TestGetOptionalUser:
    def test_returns_user_when_authenticated(self) -> None:
        user = _make_user(Role.READ_ONLY)
        ctx = AuthContext(authenticated=True, user=user, provider=AuthProvider.API_KEY)
        result = get_optional_user(ctx)
        assert result is user

    def test_returns_none_for_anonymous_context(self) -> None:
        ctx = AuthContext(authenticated=False)
        result = get_optional_user(ctx)
        assert result is None


# ── require_role ──────────────────────────────────────────────────────────────


@pytest.mark.unit
class TestRequireRole:
    def test_passes_when_role_meets_minimum(self) -> None:
        user = _make_user(Role.RESEARCHER)
        guard = require_role(Role.RESEARCHER)
        result = guard(user)
        assert result is user

    def test_passes_when_role_exceeds_minimum(self) -> None:
        user = _make_user(Role.ADMINISTRATOR)
        guard = require_role(Role.RESEARCHER)
        result = guard(user)
        assert result is user

    def test_raises_when_role_below_minimum(self) -> None:
        user = _make_user(Role.READ_ONLY)
        guard = require_role(Role.RESEARCHER)
        with pytest.raises(InsufficientRoleError) as exc_info:
            guard(user)
        assert "researcher" in exc_info.value.message.lower()

    def test_administrator_passes_any_role_guard(self) -> None:
        user = _make_user(Role.ADMINISTRATOR)
        for role in Role:
            guard = require_role(role)
            assert guard(user) is user

    def test_read_only_fails_reviewer_guard(self) -> None:
        user = _make_user(Role.READ_ONLY)
        with pytest.raises(InsufficientRoleError):
            require_role(Role.REVIEWER)(user)


# ── require_permission ────────────────────────────────────────────────────────


@pytest.mark.unit
class TestRequirePermission:
    def test_passes_when_permission_held(self) -> None:
        user = _make_user(Role.RESEARCHER)
        guard = require_permission(Permission.EXPERIMENTS_WRITE)
        result = guard(user)
        assert result is user

    def test_raises_when_permission_missing(self) -> None:
        user = _make_user(Role.READ_ONLY)
        guard = require_permission(Permission.EXPERIMENTS_WRITE)
        with pytest.raises(InsufficientPermissionsError) as exc_info:
            guard(user)
        assert "experiments:write" in exc_info.value.message

    def test_admin_passes_any_permission_guard(self) -> None:
        user = _make_user(Role.ADMINISTRATOR)
        for perm in Permission:
            guard = require_permission(perm)
            assert guard(user) is user


# ── require_any_permission ────────────────────────────────────────────────────


@pytest.mark.unit
class TestRequireAnyPermission:
    def test_passes_when_at_least_one_held(self) -> None:
        user = _make_user(Role.READ_ONLY)
        guard = require_any_permission(
            Permission.EXPERIMENTS_DELETE,  # not held
            Permission.EXPERIMENTS_READ,  # held
        )
        result = guard(user)
        assert result is user

    def test_raises_when_none_held(self) -> None:
        user = _make_user(Role.READ_ONLY)
        guard = require_any_permission(
            Permission.EXPERIMENTS_DELETE,
            Permission.SETTINGS_ADMIN,
        )
        with pytest.raises(InsufficientPermissionsError):
            guard(user)


# ── require_all_permissions ───────────────────────────────────────────────────


@pytest.mark.unit
class TestRequireAllPermissions:
    def test_passes_when_all_held(self) -> None:
        user = _make_user(Role.RESEARCHER)
        guard = require_all_permissions(
            Permission.EXPERIMENTS_READ,
            Permission.EXPERIMENTS_WRITE,
        )
        result = guard(user)
        assert result is user

    def test_raises_when_any_missing(self) -> None:
        user = _make_user(Role.RESEARCHER)
        guard = require_all_permissions(
            Permission.EXPERIMENTS_READ,
            Permission.EXPERIMENTS_DELETE,  # not held by researcher
        )
        with pytest.raises(InsufficientPermissionsError) as exc_info:
            guard(user)
        assert "experiments:delete" in exc_info.value.message

    def test_raises_lists_all_missing_in_message(self) -> None:
        user = _make_user(Role.READ_ONLY)
        guard = require_all_permissions(
            Permission.EXPERIMENTS_DELETE,
            Permission.SETTINGS_ADMIN,
        )
        with pytest.raises(InsufficientPermissionsError) as exc_info:
            guard(user)
        msg = exc_info.value.message
        assert "experiments:delete" in msg
        assert "settings:admin" in msg

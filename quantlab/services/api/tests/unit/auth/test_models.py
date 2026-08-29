"""Unit tests for auth domain models.

Covers:
- Role hierarchy comparisons
- Role.at_least / Role.implies
- Permission enum values
- ROLE_DEFAULT_PERMISSIONS mappings
- default_permissions_for helper
- TokenCredential expiry logic
- CurrentUser construction, permission/role checks
- CurrentUser.from_credential factory
- AuthContext properties
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from quantlab_api.auth.models import (
    AuthContext,
    AuthProvider,
    CurrentUser,
    Permission,
    Role,
    TokenCredential,
    default_permissions_for,
)


# ── Role tests ────────────────────────────────────────────────────────────────


@pytest.mark.unit
class TestRole:
    def test_read_only_is_lowest(self) -> None:
        assert Role.READ_ONLY < Role.RESEARCHER

    def test_researcher_above_read_only(self) -> None:
        assert Role.RESEARCHER > Role.READ_ONLY

    def test_reviewer_above_researcher(self) -> None:
        assert Role.REVIEWER > Role.RESEARCHER

    def test_administrator_is_highest(self) -> None:
        assert Role.ADMINISTRATOR > Role.REVIEWER

    def test_at_least_same_role(self) -> None:
        assert Role.RESEARCHER.at_least(Role.RESEARCHER)

    def test_at_least_higher_satisfies_lower(self) -> None:
        assert Role.ADMINISTRATOR.at_least(Role.READ_ONLY)

    def test_at_least_lower_fails_higher(self) -> None:
        assert not Role.READ_ONLY.at_least(Role.RESEARCHER)

    def test_implies_is_alias_for_at_least(self) -> None:
        assert Role.REVIEWER.implies(Role.READ_ONLY)
        assert not Role.READ_ONLY.implies(Role.REVIEWER)

    def test_ge_operator(self) -> None:
        assert Role.ADMINISTRATOR >= Role.ADMINISTRATOR
        assert Role.ADMINISTRATOR >= Role.READ_ONLY

    def test_le_operator(self) -> None:
        assert Role.READ_ONLY <= Role.RESEARCHER
        assert Role.RESEARCHER <= Role.RESEARCHER

    def test_lt_operator(self) -> None:
        assert Role.READ_ONLY < Role.RESEARCHER

    def test_gt_operator(self) -> None:
        assert Role.ADMINISTRATOR > Role.REVIEWER

    def test_ge_non_role_returns_not_implemented(self) -> None:
        result = Role.RESEARCHER.__ge__("not_a_role")
        assert result is NotImplemented

    def test_gt_non_role_returns_not_implemented(self) -> None:
        result = Role.RESEARCHER.__gt__("not_a_role")
        assert result is NotImplemented

    def test_le_non_role_returns_not_implemented(self) -> None:
        result = Role.RESEARCHER.__le__("not_a_role")
        assert result is NotImplemented

    def test_lt_non_role_returns_not_implemented(self) -> None:
        result = Role.RESEARCHER.__lt__("not_a_role")
        assert result is NotImplemented

    def test_all_roles_have_string_values(self) -> None:
        for role in Role:
            assert isinstance(role.value, str)
            assert len(role.value) > 0


# ── Permission tests ──────────────────────────────────────────────────────────


@pytest.mark.unit
class TestPermission:
    def test_all_permissions_are_strings(self) -> None:
        for perm in Permission:
            assert isinstance(perm.value, str)

    def test_experiments_read_value(self) -> None:
        assert Permission.EXPERIMENTS_READ == "experiments:read"

    def test_settings_admin_value(self) -> None:
        assert Permission.SETTINGS_ADMIN == "settings:admin"

    def test_permission_count_covers_all_resources(self) -> None:
        # 7 resources: experiments, evidence, knowledge, validation,
        # datasets, reports (4 actions each) + settings (3 actions)
        assert len(list(Permission)) == 27


# ── ROLE_DEFAULT_PERMISSIONS tests ────────────────────────────────────────────


@pytest.mark.unit
class TestRoleDefaultPermissions:
    def test_read_only_has_only_read_permissions(self) -> None:
        perms = default_permissions_for(Role.READ_ONLY)
        for p in perms:
            assert p.value.endswith(":read")

    def test_researcher_has_write_permissions(self) -> None:
        perms = default_permissions_for(Role.RESEARCHER)
        assert Permission.EXPERIMENTS_WRITE in perms

    def test_reviewer_has_delete_permissions(self) -> None:
        perms = default_permissions_for(Role.REVIEWER)
        assert Permission.EXPERIMENTS_DELETE in perms

    def test_administrator_has_all_permissions(self) -> None:
        perms = default_permissions_for(Role.ADMINISTRATOR)
        assert perms == frozenset(Permission)

    def test_researcher_has_all_read_only_perms(self) -> None:
        ro = default_permissions_for(Role.READ_ONLY)
        researcher = default_permissions_for(Role.RESEARCHER)
        assert ro.issubset(researcher)

    def test_reviewer_has_all_researcher_perms(self) -> None:
        researcher = default_permissions_for(Role.RESEARCHER)
        reviewer = default_permissions_for(Role.REVIEWER)
        assert researcher.issubset(reviewer)

    def test_administrator_has_all_reviewer_perms(self) -> None:
        reviewer = default_permissions_for(Role.REVIEWER)
        admin = default_permissions_for(Role.ADMINISTRATOR)
        assert reviewer.issubset(admin)

    def test_settings_admin_only_for_administrator(self) -> None:
        assert Permission.SETTINGS_ADMIN not in default_permissions_for(Role.REVIEWER)
        assert Permission.SETTINGS_ADMIN in default_permissions_for(Role.ADMINISTRATOR)

    def test_settings_write_not_in_read_only(self) -> None:
        assert Permission.SETTINGS_WRITE not in default_permissions_for(Role.READ_ONLY)


# ── TokenCredential tests ─────────────────────────────────────────────────────


@pytest.mark.unit
class TestTokenCredential:
    def _make_api_key_credential(self, expires_at: datetime | None = None) -> TokenCredential:
        return TokenCredential(provider=AuthProvider.API_KEY, expires_at=expires_at)

    def test_is_expired_false_when_no_expiry(self) -> None:
        cred = self._make_api_key_credential()
        assert cred.is_expired is False

    def test_is_expired_false_when_future_expiry(self) -> None:
        future = datetime.now(UTC) + timedelta(hours=1)
        cred = self._make_api_key_credential(expires_at=future)
        assert cred.is_expired is False

    def test_is_expired_true_when_past_expiry(self) -> None:
        past = datetime.now(UTC) - timedelta(seconds=1)
        cred = self._make_api_key_credential(expires_at=past)
        assert cred.is_expired is True

    def test_provider_field_is_set(self) -> None:
        cred = TokenCredential(provider=AuthProvider.BEARER_TOKEN)
        assert cred.provider == AuthProvider.BEARER_TOKEN

    def test_token_id_is_uuid_string(self) -> None:
        import uuid

        cred = TokenCredential(provider=AuthProvider.API_KEY)
        uuid.UUID(cred.token_id)  # raises ValueError if not valid UUID

    def test_model_is_frozen(self) -> None:
        cred = TokenCredential(provider=AuthProvider.API_KEY)
        with pytest.raises(Exception):  # ValidationError or AttributeError
            cred.provider = AuthProvider.BEARER_TOKEN  # type: ignore[misc]

    def test_issued_at_is_utc(self) -> None:
        cred = TokenCredential(provider=AuthProvider.API_KEY)
        assert cred.issued_at.tzinfo is not None


# ── CurrentUser tests ─────────────────────────────────────────────────────────


@pytest.mark.unit
class TestCurrentUser:
    @pytest.fixture()
    def researcher_user(self) -> CurrentUser:
        cred = TokenCredential(provider=AuthProvider.API_KEY)
        return CurrentUser.from_credential(
            user_id="usr-001",
            username="alice",
            role=Role.RESEARCHER,
            credential=cred,
        )

    @pytest.fixture()
    def admin_user(self) -> CurrentUser:
        cred = TokenCredential(provider=AuthProvider.API_KEY)
        return CurrentUser.from_credential(
            user_id="usr-admin",
            username="admin",
            role=Role.ADMINISTRATOR,
            credential=cred,
        )

    def test_user_has_role_researcher(self, researcher_user: CurrentUser) -> None:
        assert researcher_user.has_role(Role.READ_ONLY)
        assert researcher_user.has_role(Role.RESEARCHER)
        assert not researcher_user.has_role(Role.REVIEWER)

    def test_user_has_permission_experiments_read(
        self, researcher_user: CurrentUser
    ) -> None:
        assert researcher_user.has_permission(Permission.EXPERIMENTS_READ)

    def test_researcher_has_experiments_write(
        self, researcher_user: CurrentUser
    ) -> None:
        assert researcher_user.has_permission(Permission.EXPERIMENTS_WRITE)

    def test_researcher_lacks_experiments_delete(
        self, researcher_user: CurrentUser
    ) -> None:
        assert not researcher_user.has_permission(Permission.EXPERIMENTS_DELETE)

    def test_admin_has_all_permissions(self, admin_user: CurrentUser) -> None:
        for perm in Permission:
            assert admin_user.has_permission(perm)

    def test_has_any_permission_true_when_one_matches(
        self, researcher_user: CurrentUser
    ) -> None:
        assert researcher_user.has_any_permission(
            Permission.EXPERIMENTS_DELETE,  # not held
            Permission.EXPERIMENTS_READ,  # held
        )

    def test_has_any_permission_false_when_none_match(
        self, researcher_user: CurrentUser
    ) -> None:
        assert not researcher_user.has_any_permission(
            Permission.EXPERIMENTS_DELETE,
            Permission.SETTINGS_ADMIN,
        )

    def test_has_all_permissions_true(self, researcher_user: CurrentUser) -> None:
        assert researcher_user.has_all_permissions(
            Permission.EXPERIMENTS_READ,
            Permission.EVIDENCE_READ,
        )

    def test_has_all_permissions_false_when_one_missing(
        self, researcher_user: CurrentUser
    ) -> None:
        assert not researcher_user.has_all_permissions(
            Permission.EXPERIMENTS_READ,
            Permission.EXPERIMENTS_DELETE,
        )

    def test_from_credential_role_defaults_applied(self) -> None:
        cred = TokenCredential(provider=AuthProvider.API_KEY)
        user = CurrentUser.from_credential(
            user_id="x", username="x", role=Role.READ_ONLY, credential=cred
        )
        assert Permission.EXPERIMENTS_READ in user.permissions
        assert Permission.EXPERIMENTS_WRITE not in user.permissions

    def test_from_credential_extra_permissions_merged(self) -> None:
        cred = TokenCredential(provider=AuthProvider.API_KEY)
        extra = frozenset({Permission.SETTINGS_ADMIN})
        user = CurrentUser.from_credential(
            user_id="x",
            username="x",
            role=Role.READ_ONLY,
            credential=cred,
            extra_permissions=extra,
        )
        assert Permission.SETTINGS_ADMIN in user.permissions

    def test_user_model_is_frozen(self, researcher_user: CurrentUser) -> None:
        with pytest.raises(Exception):
            researcher_user.role = Role.ADMINISTRATOR  # type: ignore[misc]

    def test_user_provider_matches_credential_provider(
        self, researcher_user: CurrentUser
    ) -> None:
        assert researcher_user.provider == AuthProvider.API_KEY

    def test_metadata_defaults_to_empty_dict(self) -> None:
        cred = TokenCredential(provider=AuthProvider.API_KEY)
        user = CurrentUser.from_credential(
            user_id="u", username="u", role=Role.READ_ONLY, credential=cred
        )
        assert user.metadata == {}


# ── AuthContext tests ─────────────────────────────────────────────────────────


@pytest.mark.unit
class TestAuthContext:
    def test_unauthenticated_context_is_anonymous(self) -> None:
        ctx = AuthContext(authenticated=False)
        assert ctx.is_anonymous is True

    def test_authenticated_context_is_not_anonymous(self) -> None:
        cred = TokenCredential(provider=AuthProvider.API_KEY)
        user = CurrentUser.from_credential(
            user_id="u", username="u", role=Role.READ_ONLY, credential=cred
        )
        ctx = AuthContext(authenticated=True, user=user, provider=AuthProvider.API_KEY)
        assert ctx.is_anonymous is False

    def test_no_user_with_authenticated_true_is_still_anonymous(self) -> None:
        ctx = AuthContext(authenticated=True, user=None)
        assert ctx.is_anonymous is True

    def test_context_is_frozen(self) -> None:
        ctx = AuthContext(authenticated=False)
        with pytest.raises(Exception):
            ctx.authenticated = True  # type: ignore[misc]

    def test_default_context_has_no_user(self) -> None:
        ctx = AuthContext()
        assert ctx.user is None
        assert ctx.authenticated is False

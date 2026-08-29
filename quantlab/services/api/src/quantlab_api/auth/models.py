"""Auth domain models – roles, permissions, identities, credentials.

All models are immutable (frozen Pydantic) to prevent accidental mutation
after construction.  No ORM or database coupling; these are pure domain
value objects.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, FrozenSet

from pydantic import BaseModel, Field


# ── Roles ─────────────────────────────────────────────────────────────────────


class Role(StrEnum):
    """QuantLab user roles in ascending privilege order.

    Hierarchy (lowest → highest):
        READ_ONLY < RESEARCHER < REVIEWER < ADMINISTRATOR
    """

    READ_ONLY = "read_only"
    RESEARCHER = "researcher"
    REVIEWER = "reviewer"
    ADMINISTRATOR = "administrator"

    # -----------------------------------------------------------------------
    # Hierarchy helpers
    # -----------------------------------------------------------------------

    _ORDER: dict[str, int]  # populated after class body

    def __ge__(self, other: object) -> bool:  # type: ignore[override]
        if not isinstance(other, Role):
            return NotImplemented
        return _ROLE_ORDER[self] >= _ROLE_ORDER[other]

    def __gt__(self, other: object) -> bool:  # type: ignore[override]
        if not isinstance(other, Role):
            return NotImplemented
        return _ROLE_ORDER[self] > _ROLE_ORDER[other]

    def __le__(self, other: object) -> bool:  # type: ignore[override]
        if not isinstance(other, Role):
            return NotImplemented
        return _ROLE_ORDER[self] <= _ROLE_ORDER[other]

    def __lt__(self, other: object) -> bool:  # type: ignore[override]
        if not isinstance(other, Role):
            return NotImplemented
        return _ROLE_ORDER[self] < _ROLE_ORDER[other]

    def at_least(self, minimum: Role) -> bool:
        """Return True when this role meets or exceeds *minimum*."""
        return _ROLE_ORDER[self] >= _ROLE_ORDER[minimum]

    def implies(self, other: Role) -> bool:
        """Return True when this role has *at least* the privilege of *other*."""
        return self.at_least(other)


# Role ordinal (defined outside the class to avoid StrEnum metaclass quirks).
_ROLE_ORDER: dict[Role, int] = {
    Role.READ_ONLY: 0,
    Role.RESEARCHER: 1,
    Role.REVIEWER: 2,
    Role.ADMINISTRATOR: 3,
}


# ── Permissions ───────────────────────────────────────────────────────────────


class Permission(StrEnum):
    """Fine-grained permission flags for each resource domain.

    Naming convention: ``<resource>:<action>``
    Actions: read · write · delete · admin
    """

    # Experiments
    EXPERIMENTS_READ = "experiments:read"
    EXPERIMENTS_WRITE = "experiments:write"
    EXPERIMENTS_DELETE = "experiments:delete"
    EXPERIMENTS_ADMIN = "experiments:admin"

    # Evidence
    EVIDENCE_READ = "evidence:read"
    EVIDENCE_WRITE = "evidence:write"
    EVIDENCE_DELETE = "evidence:delete"
    EVIDENCE_ADMIN = "evidence:admin"

    # Knowledge
    KNOWLEDGE_READ = "knowledge:read"
    KNOWLEDGE_WRITE = "knowledge:write"
    KNOWLEDGE_DELETE = "knowledge:delete"
    KNOWLEDGE_ADMIN = "knowledge:admin"

    # Validation
    VALIDATION_READ = "validation:read"
    VALIDATION_WRITE = "validation:write"
    VALIDATION_DELETE = "validation:delete"
    VALIDATION_ADMIN = "validation:admin"

    # Datasets
    DATASETS_READ = "datasets:read"
    DATASETS_WRITE = "datasets:write"
    DATASETS_DELETE = "datasets:delete"
    DATASETS_ADMIN = "datasets:admin"

    # Reports
    REPORTS_READ = "reports:read"
    REPORTS_WRITE = "reports:write"
    REPORTS_DELETE = "reports:delete"
    REPORTS_ADMIN = "reports:admin"

    # Settings
    SETTINGS_READ = "settings:read"
    SETTINGS_WRITE = "settings:write"
    SETTINGS_ADMIN = "settings:admin"


# ── Default role → permission mapping ────────────────────────────────────────

_READ_ONLY_PERMISSIONS: frozenset[Permission] = frozenset(
    {
        Permission.EXPERIMENTS_READ,
        Permission.EVIDENCE_READ,
        Permission.KNOWLEDGE_READ,
        Permission.VALIDATION_READ,
        Permission.DATASETS_READ,
        Permission.REPORTS_READ,
        Permission.SETTINGS_READ,
    }
)

_RESEARCHER_PERMISSIONS: frozenset[Permission] = _READ_ONLY_PERMISSIONS | frozenset(
    {
        Permission.EXPERIMENTS_WRITE,
        Permission.EVIDENCE_WRITE,
        Permission.KNOWLEDGE_WRITE,
        Permission.VALIDATION_WRITE,
        Permission.DATASETS_WRITE,
        Permission.REPORTS_WRITE,
    }
)

_REVIEWER_PERMISSIONS: frozenset[Permission] = _RESEARCHER_PERMISSIONS | frozenset(
    {
        Permission.EXPERIMENTS_DELETE,
        Permission.EVIDENCE_DELETE,
        Permission.KNOWLEDGE_DELETE,
        Permission.VALIDATION_DELETE,
        Permission.DATASETS_DELETE,
        Permission.REPORTS_DELETE,
    }
)

_ADMINISTRATOR_PERMISSIONS: frozenset[Permission] = frozenset(Permission)

ROLE_DEFAULT_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.READ_ONLY: _READ_ONLY_PERMISSIONS,
    Role.RESEARCHER: _RESEARCHER_PERMISSIONS,
    Role.REVIEWER: _REVIEWER_PERMISSIONS,
    Role.ADMINISTRATOR: _ADMINISTRATOR_PERMISSIONS,
}


def default_permissions_for(role: Role) -> frozenset[Permission]:
    """Return the default permission set for a given role."""
    return ROLE_DEFAULT_PERMISSIONS[role]


# ── Auth provider enumeration ─────────────────────────────────────────────────


class AuthProvider(StrEnum):
    """Supported authentication providers / credential types."""

    API_KEY = "api_key"
    BEARER_TOKEN = "bearer_token"


# ── Credential model ──────────────────────────────────────────────────────────


class TokenCredential(BaseModel):
    """An abstract bearer-token credential.

    The token value is *never* stored after initial extraction; only the
    derived identity and metadata are retained.  Expiry is optional because
    API keys may be non-expiring.
    """

    model_config = {"frozen": True}

    provider: AuthProvider
    """The authentication provider that issued this credential."""

    token_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    """Stable opaque identifier for this credential (not the token value)."""

    issued_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    """UTC datetime at which the credential was issued."""

    expires_at: datetime | None = None
    """Optional UTC expiry.  ``None`` means the credential does not expire."""

    metadata: dict[str, Any] = Field(default_factory=dict)
    """Arbitrary provider-supplied metadata (e.g. key name, scopes)."""

    @property
    def is_expired(self) -> bool:
        """Return True when the credential has passed its expiry."""
        if self.expires_at is None:
            return False
        return datetime.now(UTC) >= self.expires_at


# ── Identity / current-user model ─────────────────────────────────────────────


class CurrentUser(BaseModel):
    """Resolved, authenticated identity attached to a request.

    Immutable after construction.  The ``permissions`` set is the union of
    role defaults and any credential-level grants/overrides.
    """

    model_config = {"frozen": True}

    user_id: str
    """Stable, opaque user identifier (e.g. API key hash prefix, token sub)."""

    username: str
    """Human-readable display name (e.g. key label, token subject)."""

    role: Role
    """Primary role assigned to this identity."""

    permissions: FrozenSet[Permission] = Field(default_factory=frozenset)
    """Effective permission set for this request."""

    provider: AuthProvider
    """The authentication provider that authenticated this identity."""

    credential: TokenCredential
    """The validated credential that produced this identity."""

    metadata: dict[str, Any] = Field(default_factory=dict)
    """Arbitrary identity metadata (never include secrets here)."""

    def has_permission(self, permission: Permission) -> bool:
        """Return True when the user holds *permission*."""
        return permission in self.permissions

    def has_role(self, minimum: Role) -> bool:
        """Return True when the user's role meets or exceeds *minimum*."""
        return self.role.at_least(minimum)

    def has_any_permission(self, *permissions: Permission) -> bool:
        """Return True when the user holds at least one of *permissions*."""
        return any(p in self.permissions for p in permissions)

    def has_all_permissions(self, *permissions: Permission) -> bool:
        """Return True when the user holds all of *permissions*."""
        return all(p in self.permissions for p in permissions)

    @classmethod
    def from_credential(
        cls,
        *,
        user_id: str,
        username: str,
        role: Role,
        credential: TokenCredential,
        extra_permissions: frozenset[Permission] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> CurrentUser:
        """Build a CurrentUser with role-default permissions optionally augmented."""
        perms = default_permissions_for(role)
        if extra_permissions:
            perms = perms | extra_permissions
        return cls(
            user_id=user_id,
            username=username,
            role=role,
            permissions=perms,
            provider=credential.provider,
            credential=credential,
            metadata=metadata or {},
        )


# ── Request auth context ──────────────────────────────────────────────────────


class AuthContext(BaseModel):
    """Per-request authentication context stored in ``request.state``."""

    model_config = {"frozen": True}

    user: CurrentUser | None = None
    """Resolved user identity.  ``None`` for unauthenticated requests."""

    authenticated: bool = False
    """True only when a valid credential was successfully verified."""

    provider: AuthProvider | None = None
    """Which provider performed authentication."""

    raw_scheme: str | None = None
    """The raw authentication scheme extracted from the request headers."""

    @property
    def is_anonymous(self) -> bool:
        return not self.authenticated or self.user is None

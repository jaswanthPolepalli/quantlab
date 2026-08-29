"""QuantLab Authentication & Authorization Foundation.

Public surface for the auth package.  Import from here rather than from
sub-modules to preserve encapsulation and enable future refactoring.

Typical usage
-------------
>>> from quantlab_api.auth import CurrentUser, Role, Permission
>>> from quantlab_api.auth.dependencies import require_role, require_permission
"""

from __future__ import annotations

from quantlab_api.auth.exceptions import (
    AuthenticationError,
    ExpiredCredentialError,
    InsufficientPermissionsError,
    InsufficientRoleError,
    InvalidCredentialError,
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

__all__ = [
    # Exceptions
    "AuthenticationError",
    "ExpiredCredentialError",
    "InsufficientPermissionsError",
    "InsufficientRoleError",
    "InvalidCredentialError",
    "MissingCredentialError",
    # Models
    "AuthContext",
    "AuthProvider",
    "CurrentUser",
    "Permission",
    "Role",
    "TokenCredential",
]

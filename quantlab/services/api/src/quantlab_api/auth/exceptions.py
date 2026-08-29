"""Authentication and authorisation exceptions.

All exceptions derive from :class:`AuthenticationError` so callers can
catch the whole family with a single except clause.  Each subclass maps
to a specific HTTP semantics and error code used by the middleware.

Design rules
------------
- Never include raw credential values in exception messages.
- ``error_code`` is machine-readable and stable (used in ApiResponse).
- ``status_code`` is the HTTP status that the middleware will return.
"""

from __future__ import annotations


class AuthenticationError(Exception):
    """Base class for all authentication / authorisation failures.

    Parameters
    ----------
    message:
        Human-readable description (safe to surface to clients).
    error_code:
        Machine-readable code included in the ``ApiResponse`` envelope.
    status_code:
        HTTP status code that the middleware should return.
    """

    error_code: str = "AUTH_ERROR"
    status_code: int = 401

    def __init__(
        self,
        message: str = "Authentication failed.",
        *,
        error_code: str | None = None,
        status_code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if error_code is not None:
            self.error_code = error_code
        if status_code is not None:
            self.status_code = status_code


class MissingCredentialError(AuthenticationError):
    """No authentication credential was present in the request.

    Raised when the request contains neither an ``X-API-Key`` header nor
    an ``Authorization`` header.
    """

    error_code = "MISSING_CREDENTIAL"
    status_code = 401

    def __init__(self, message: str = "Authentication credential is required.") -> None:
        super().__init__(message)


class InvalidCredentialError(AuthenticationError):
    """The credential supplied is syntactically or semantically invalid.

    Raised when:
    - The API key does not match any known key.
    - The bearer token cannot be decoded or has an invalid signature.
    - The scheme is unrecognised.
    """

    error_code = "INVALID_CREDENTIAL"
    status_code = 401

    def __init__(self, message: str = "The supplied credential is invalid.") -> None:
        super().__init__(message)


class ExpiredCredentialError(AuthenticationError):
    """The credential has passed its expiry date/time.

    Distinct from :class:`InvalidCredentialError` so that clients can
    distinguish "never valid" from "was valid but has since expired".
    """

    error_code = "EXPIRED_CREDENTIAL"
    status_code = 401

    def __init__(self, message: str = "The credential has expired.") -> None:
        super().__init__(message)


class InsufficientRoleError(AuthenticationError):
    """The authenticated user's role does not meet the endpoint requirement.

    HTTP 403 (Forbidden) because the identity *is* known but lacks privilege.
    """

    error_code = "INSUFFICIENT_ROLE"
    status_code = 403

    def __init__(
        self,
        message: str = "Your role does not permit this action.",
        *,
        required_role: str | None = None,
    ) -> None:
        if required_role:
            message = f"Role '{required_role}' or higher is required."
        super().__init__(message)
        self.required_role = required_role


class InsufficientPermissionsError(AuthenticationError):
    """The authenticated user lacks a required permission.

    HTTP 403 (Forbidden) because the identity *is* known but lacks the
    specific permission for this resource/action.
    """

    error_code = "INSUFFICIENT_PERMISSIONS"
    status_code = 403

    def __init__(
        self,
        message: str = "You do not have permission to perform this action.",
        *,
        required_permission: str | None = None,
    ) -> None:
        if required_permission:
            message = f"Permission '{required_permission}' is required."
        super().__init__(message)
        self.required_permission = required_permission

"""Unit tests for authentication exception hierarchy.

Covers:
- Exception inheritance chain
- Default error codes and status codes
- Custom message override
- error_code / status_code override via constructor
- required_role / required_permission attributes
"""

from __future__ import annotations

import pytest

from quantlab_api.auth.exceptions import (
    AuthenticationError,
    ExpiredCredentialError,
    InsufficientPermissionsError,
    InsufficientRoleError,
    InvalidCredentialError,
    MissingCredentialError,
)


@pytest.mark.unit
class TestAuthenticationError:
    def test_base_is_exception(self) -> None:
        exc = AuthenticationError()
        assert isinstance(exc, Exception)

    def test_default_error_code(self) -> None:
        exc = AuthenticationError()
        assert exc.error_code == "AUTH_ERROR"

    def test_default_status_code(self) -> None:
        exc = AuthenticationError()
        assert exc.status_code == 401

    def test_custom_message(self) -> None:
        exc = AuthenticationError("custom msg")
        assert str(exc) == "custom msg"
        assert exc.message == "custom msg"

    def test_override_error_code(self) -> None:
        exc = AuthenticationError(error_code="CUSTOM_CODE")
        assert exc.error_code == "CUSTOM_CODE"

    def test_override_status_code(self) -> None:
        exc = AuthenticationError(status_code=403)
        assert exc.status_code == 403


@pytest.mark.unit
class TestMissingCredentialError:
    def test_inherits_from_authentication_error(self) -> None:
        exc = MissingCredentialError()
        assert isinstance(exc, AuthenticationError)

    def test_default_error_code(self) -> None:
        assert MissingCredentialError().error_code == "MISSING_CREDENTIAL"

    def test_status_code_is_401(self) -> None:
        assert MissingCredentialError().status_code == 401

    def test_custom_message(self) -> None:
        exc = MissingCredentialError("need a key")
        assert exc.message == "need a key"


@pytest.mark.unit
class TestInvalidCredentialError:
    def test_inherits_from_authentication_error(self) -> None:
        assert isinstance(InvalidCredentialError(), AuthenticationError)

    def test_default_error_code(self) -> None:
        assert InvalidCredentialError().error_code == "INVALID_CREDENTIAL"

    def test_status_code_is_401(self) -> None:
        assert InvalidCredentialError().status_code == 401


@pytest.mark.unit
class TestExpiredCredentialError:
    def test_inherits_from_authentication_error(self) -> None:
        assert isinstance(ExpiredCredentialError(), AuthenticationError)

    def test_default_error_code(self) -> None:
        assert ExpiredCredentialError().error_code == "EXPIRED_CREDENTIAL"

    def test_status_code_is_401(self) -> None:
        assert ExpiredCredentialError().status_code == 401

    def test_distinct_from_invalid_credential(self) -> None:
        assert ExpiredCredentialError.error_code != InvalidCredentialError.error_code


@pytest.mark.unit
class TestInsufficientRoleError:
    def test_inherits_from_authentication_error(self) -> None:
        assert isinstance(InsufficientRoleError(), AuthenticationError)

    def test_default_error_code(self) -> None:
        assert InsufficientRoleError().error_code == "INSUFFICIENT_ROLE"

    def test_status_code_is_403(self) -> None:
        assert InsufficientRoleError().status_code == 403

    def test_required_role_in_message(self) -> None:
        exc = InsufficientRoleError(required_role="administrator")
        assert "administrator" in exc.message

    def test_required_role_attribute(self) -> None:
        exc = InsufficientRoleError(required_role="reviewer")
        assert exc.required_role == "reviewer"

    def test_no_required_role_uses_default_message(self) -> None:
        exc = InsufficientRoleError()
        assert exc.required_role is None
        assert len(exc.message) > 0


@pytest.mark.unit
class TestInsufficientPermissionsError:
    def test_inherits_from_authentication_error(self) -> None:
        assert isinstance(InsufficientPermissionsError(), AuthenticationError)

    def test_default_error_code(self) -> None:
        assert InsufficientPermissionsError().error_code == "INSUFFICIENT_PERMISSIONS"

    def test_status_code_is_403(self) -> None:
        assert InsufficientPermissionsError().status_code == 403

    def test_required_permission_in_message(self) -> None:
        exc = InsufficientPermissionsError(required_permission="experiments:delete")
        assert "experiments:delete" in exc.message

    def test_required_permission_attribute(self) -> None:
        exc = InsufficientPermissionsError(required_permission="settings:admin")
        assert exc.required_permission == "settings:admin"

    def test_no_required_permission_uses_default_message(self) -> None:
        exc = InsufficientPermissionsError()
        assert exc.required_permission is None
        assert len(exc.message) > 0


@pytest.mark.unit
class TestExceptionHierarchy:
    """Verify all exceptions are catchable as AuthenticationError."""

    def test_catch_missing_credential_as_base(self) -> None:
        with pytest.raises(AuthenticationError):
            raise MissingCredentialError()

    def test_catch_invalid_credential_as_base(self) -> None:
        with pytest.raises(AuthenticationError):
            raise InvalidCredentialError()

    def test_catch_expired_credential_as_base(self) -> None:
        with pytest.raises(AuthenticationError):
            raise ExpiredCredentialError()

    def test_catch_insufficient_role_as_base(self) -> None:
        with pytest.raises(AuthenticationError):
            raise InsufficientRoleError()

    def test_catch_insufficient_permissions_as_base(self) -> None:
        with pytest.raises(AuthenticationError):
            raise InsufficientPermissionsError()

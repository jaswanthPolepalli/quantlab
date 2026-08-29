"""FastAPI dependency-injection helpers for authentication and authorisation.

Usage
-----
Protect an endpoint by declaring a dependency on :func:`get_current_user`
or the higher-level guards :func:`require_role` / :func:`require_permission`.

    from quantlab_api.auth.dependencies import get_current_user, require_role
    from quantlab_api.auth.models import Role

    @router.get("/experiments")
    def list_experiments(
        user: CurrentUser = Depends(get_current_user),
    ) -> ...:
        ...

    @router.delete("/experiments/{id}")
    def delete_experiment(
        _: CurrentUser = Depends(require_role(Role.REVIEWER)),
    ) -> ...:
        ...

All guards raise :class:`~quantlab_api.auth.exceptions.AuthenticationError`
subclasses, which the :class:`~quantlab_api.auth.middleware.AuthMiddleware`
converts into standardised ``ApiResponse`` error envelopes.
"""

from __future__ import annotations

from typing import Callable

from fastapi import Depends, HTTPException, Request

from quantlab_api.auth.exceptions import (
    InsufficientPermissionsError,
    InsufficientRoleError,
    MissingCredentialError,
)
from quantlab_api.auth.models import AuthContext, CurrentUser, Permission, Role


# ── Core dependency ───────────────────────────────────────────────────────────


def get_auth_context(request: Request) -> AuthContext:
    """Return the :class:`AuthContext` attached by the auth middleware.

    Raises :class:`~quantlab_api.auth.exceptions.MissingCredentialError`
    when the middleware did not populate ``request.state.auth_context``
    (e.g. auth middleware not registered).
    """
    ctx: AuthContext | None = getattr(request.state, "auth_context", None)
    if ctx is None:
        raise MissingCredentialError("Auth middleware is not installed.")
    return ctx


def get_current_user(
    ctx: AuthContext = Depends(get_auth_context),
) -> CurrentUser:
    """Return the authenticated :class:`CurrentUser` for the current request.

    Raises ``HTTPException(401)`` when the request is unauthenticated so that
    FastAPI's exception-handler machinery converts it to the ApiResponse envelope.
    """
    if ctx.is_anonymous or ctx.user is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication credential is required.",
        )
    return ctx.user


def get_optional_user(
    ctx: AuthContext = Depends(get_auth_context),
) -> CurrentUser | None:
    """Return the authenticated user or ``None`` for unauthenticated requests.

    Useful for endpoints that behave differently for authenticated vs.
    anonymous users without hard-rejecting unauthenticated requests.
    """
    return ctx.user if not ctx.is_anonymous else None


# ── Role guards ───────────────────────────────────────────────────────────────


def require_role(minimum: Role) -> Callable[..., CurrentUser]:
    """Return a FastAPI dependency that enforces a minimum role.

    Parameters
    ----------
    minimum:
        The lowest :class:`~quantlab_api.auth.models.Role` that satisfies
        the guard.  Users with an equal or higher role are permitted.

    Returns
    -------
    Callable
        A FastAPI-compatible dependency callable.

    Example
    -------
    ::

        @router.post("/experiments")
        def create(user: CurrentUser = Depends(require_role(Role.RESEARCHER))):
            ...
    """

    def _guard(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if not user.has_role(minimum):
            raise InsufficientRoleError(required_role=minimum.value)
        return user

    return _guard


# ── Permission guards ─────────────────────────────────────────────────────────


def require_permission(permission: Permission) -> Callable[..., CurrentUser]:
    """Return a FastAPI dependency that enforces a single permission.

    Parameters
    ----------
    permission:
        The :class:`~quantlab_api.auth.models.Permission` required to
        access the endpoint.

    Returns
    -------
    Callable
        A FastAPI-compatible dependency callable.
    """

    def _guard(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if not user.has_permission(permission):
            raise InsufficientPermissionsError(required_permission=permission.value)
        return user

    return _guard


def require_any_permission(*permissions: Permission) -> Callable[..., CurrentUser]:
    """Return a dependency that requires the user to hold at least one permission.

    Parameters
    ----------
    *permissions:
        One or more :class:`~quantlab_api.auth.models.Permission` values;
        possession of *any* one grants access.
    """

    def _guard(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if not user.has_any_permission(*permissions):
            raise InsufficientPermissionsError(
                message=(
                    f"One of these permissions is required: "
                    f"{', '.join(p.value for p in permissions)}"
                )
            )
        return user

    return _guard


def require_all_permissions(*permissions: Permission) -> Callable[..., CurrentUser]:
    """Return a dependency that requires the user to hold *all* permissions.

    Parameters
    ----------
    *permissions:
        Every :class:`~quantlab_api.auth.models.Permission` in this list must
        be present in the user's effective permission set.
    """

    def _guard(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if not user.has_all_permissions(*permissions):
            missing = [p.value for p in permissions if not user.has_permission(p)]
            raise InsufficientPermissionsError(
                message=f"Missing required permissions: {', '.join(missing)}"
            )
        return user

    return _guard

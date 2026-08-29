# QuantLab Auth – Authentication & Authorization Foundation

`quantlab_api.auth` provides the authentication and authorization primitives
for the QuantLab API service.  It is intentionally **not** a full identity
platform and does **not** implement OAuth, SSO, or user registration.

---

## Architecture

```
auth/
├── __init__.py        # Public re-exports
├── models.py          # Role, Permission, CurrentUser, AuthContext, TokenCredential
├── exceptions.py      # Auth exception hierarchy
├── providers.py       # ApiKeyProvider, BearerTokenProvider, CompositeProvider
├── middleware.py      # AuthMiddleware (ASGI) – populates request.state.auth_context
├── dependencies.py    # FastAPI DI guards: get_current_user, require_role, …
└── README.md          # This file
```

---

## Roles

Roles are ordered from lowest to highest privilege:

| Role            | Value           |
|-----------------|-----------------|
| Read-only       | `read_only`     |
| Researcher      | `researcher`    |
| Reviewer        | `reviewer`      |
| Administrator   | `administrator` |

Role comparisons use rich operators (`<`, `<=`, `>=`, `>`).

```python
from quantlab_api.auth.models import Role

Role.ADMINISTRATOR >= Role.RESEARCHER  # True
Role.READ_ONLY.at_least(Role.REVIEWER)  # False
```

---

## Permissions

Each resource has `read`, `write`, `delete`, and (where applicable) `admin`
actions.  Resources: `experiments`, `evidence`, `knowledge`, `validation`,
`datasets`, `reports`, `settings`.

Default permission sets by role:

| Role            | Grants                                     |
|-----------------|--------------------------------------------|
| `read_only`     | `*:read` on all resources                  |
| `researcher`    | `read_only` + `*:write` on all resources   |
| `reviewer`      | `researcher` + `*:delete` on all resources |
| `administrator` | All permissions                            |

---

## Authentication Providers

### API Key (`X-API-Key` header)

Keys are stored as **SHA-256 hex digests** in `Settings.auth_api_keys`.
Raw keys are never stored or logged.

```python
from quantlab_api.auth.providers import ApiKeyProvider
import hashlib

key_store = {
    hashlib.sha256(b"my-secret-key").hexdigest(): {
        "user_id": "usr-001",
        "username": "alice",
        "role": "researcher",
    }
}
provider = ApiKeyProvider(key_store)
```

### Bearer Token (`Authorization: Bearer <token>` header)

Token store uses the same schema as API keys, with an optional `expires_at`
ISO-8601 UTC string.

```python
from quantlab_api.auth.providers import BearerTokenProvider

token_store = {
    hashlib.sha256(b"my-token").hexdigest(): {
        "user_id": "usr-002",
        "username": "bob",
        "role": "reviewer",
        "expires_at": "2025-12-31T23:59:59+00:00",  # optional
    }
}
provider = BearerTokenProvider(token_store)
```

Subclass `BearerTokenProvider` and override `validate_token()` for JWT, PAT,
or any other custom token scheme without touching the middleware.

### Composite (default)

`CompositeProvider` tries providers in order (API key first, then Bearer).

```python
from quantlab_api.auth.providers import CompositeProvider

composite = CompositeProvider(ApiKeyProvider(api_keys), BearerTokenProvider(tokens))
```

---

## Middleware

`AuthMiddleware` is registered in `create_app()` automatically.  It:

1. Attempts authentication via the configured provider.
2. Populates `request.state.auth_context` with an `AuthContext`.
3. Hard-rejects unauthenticated requests to **protected path prefixes**
   with a structured `ApiResponse` error envelope.
4. Publishes `auth.login` and `auth.failed` events to the kernel event
   dispatcher (when one is provided).

Public paths (health, docs) are exempt regardless of prefix matching.

```python
from quantlab_api.auth.middleware import AuthMiddleware

app.add_middleware(
    AuthMiddleware,
    provider=composite_provider,
    protected_prefixes=["/api/v1"],        # hard-reject unauthenticated
    public_paths=frozenset({"/api/v1/health"}),  # always exempt
    dispatcher=kernel_dispatcher,           # optional
)
```

---

## Dependency Injection Guards

Use these in route handlers to enforce authentication, role, or permission
requirements.

```python
from fastapi import Depends
from quantlab_api.auth.dependencies import (
    get_current_user,
    get_optional_user,
    require_role,
    require_permission,
    require_any_permission,
    require_all_permissions,
)
from quantlab_api.auth.models import Role, Permission

# Require any authenticated user
@router.get("/me")
def me(user = Depends(get_current_user)):
    return {"user_id": user.user_id}

# Require minimum role
@router.post("/experiments")
def create(user = Depends(require_role(Role.RESEARCHER))):
    ...

# Require specific permission
@router.delete("/experiments/{id}")
def delete(user = Depends(require_permission(Permission.EXPERIMENTS_DELETE))):
    ...

# Require at least one of a set of permissions
@router.get("/reports")
def reports(user = Depends(require_any_permission(
    Permission.REPORTS_READ, Permission.REPORTS_WRITE
))):
    ...

# Optional user (anonymous-friendly endpoint)
@router.get("/public")
def public(user = Depends(get_optional_user)):
    ...
```

---

## Exceptions

All exceptions inherit from `AuthenticationError` and can be caught together:

| Exception                    | Code                     | HTTP |
|------------------------------|--------------------------|------|
| `MissingCredentialError`     | `MISSING_CREDENTIAL`     | 401  |
| `InvalidCredentialError`     | `INVALID_CREDENTIAL`     | 401  |
| `ExpiredCredentialError`     | `EXPIRED_CREDENTIAL`     | 401  |
| `InsufficientRoleError`      | `INSUFFICIENT_ROLE`      | 403  |
| `InsufficientPermissionsError` | `INSUFFICIENT_PERMISSIONS` | 403 |

All errors are returned as the existing `ApiResponse` envelope:

```json
{
  "success": false,
  "data": null,
  "error": {
    "code": "MISSING_CREDENTIAL",
    "message": "Authentication credential is required.",
    "details": null
  },
  "meta": {
    "timestamp": "2025-01-01T00:00:00+00:00",
    "request_id": "...",
    "version": "0.1.0"
  }
}
```

---

## Configuration

Settings are read from the existing `quantlab_api.core.config.Settings` via
Pydantic-Settings (environment variables with `QUANTLAB_` prefix).

| Setting                     | Env var                        | Default      |
|-----------------------------|--------------------------------|--------------|
| `auth_provider_mode`        | `QUANTLAB_AUTH_PROVIDER_MODE`  | `"composite"` |
| `auth_api_keys`             | `QUANTLAB_AUTH_API_KEYS`       | `{}`         |
| `auth_token_store`          | `QUANTLAB_AUTH_TOKEN_STORE`    | `{}`         |

`auth_api_keys` and `auth_token_store` accept JSON dicts keyed by
`sha256_hex(raw_credential)`.

---

## Events

Auth events are published to the kernel `EventDispatcher` when one is
configured on the middleware.

| Event         | Payload fields                              |
|---------------|---------------------------------------------|
| `auth.login`  | `user_id`, `role`, `provider`               |
| `auth.failed` | `error_code`, `path`, `method`              |

Secrets and raw credential values are **never** included in event payloads
or log messages.

---

## Security Guarantees

- Raw API keys and bearer tokens are never stored beyond the header read.
- All credential lookups use SHA-256 digests.
- Log messages include only masked prefixes (`abcd****`).
- Internal exceptions never leak stack traces to clients.
- `CurrentUser` and `TokenCredential` are frozen Pydantic models.

---

## Testing

```bash
# From the quantlab/services/api directory, with venv activated:
pytest tests/unit/auth/ -v --tb=short
```

Coverage target: **≥ 95%** across all auth modules.

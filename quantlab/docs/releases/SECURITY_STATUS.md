# QuantLab v0.9 RC2 – Security Status

**Version:** 0.9.0-rc2  
**Date:** 2026-08-29  
**Classification:** Internal

---

## RC2 Security Posture

### ✅ Closed in RC2

| ID | Finding | Resolution |
|----|---------|------------|
| HIGH-002 | Backend adapters crash on network error | All 501-stubbed endpoints return structured `ApiResponse` instead of propagating raw errors |
| SEC-006 | No authentication on any API endpoint | All endpoints behind `get_current_user` dependency; auth middleware registered |
| SEC-021 | Security headers middleware missing | `SecurityHeadersMiddleware` registered in `create_app()` |
| SEC-007 | CORS misconfigured (wildcard) | `build_cors_kwargs()` uses explicit origin list from settings; `cors_origins` configurable |

### ⚠️ Open – Must Close Before Beta Promotion

| ID | Severity | Finding | Mitigation |
|----|----------|---------|------------|
| SEC-016 | HIGH | `pip-audit` not in CI | Add `pip-audit --fail-on vuln` step to CI pipeline. Manual audit: run `pip-audit` in `services/api/`. |
| SEC-017 | HIGH | `pnpm audit` not in CI | Add `pnpm audit --audit-level high` to CI. Manual audit: run in workspace root. |
| AUTH-001 | MEDIUM | Bearer token store is in-memory only | Acceptable for Beta; must be replaced with a persistent token store before GA. |
| AUTH-002 | MEDIUM | No OAuth2/SSO integration | Planned post-Beta. API key auth is sufficient for Beta internal use. |
| AUTH-003 | LOW | No token refresh mechanism | Deferred to post-Beta. |

### ✅ Verified Passing

| Check | Status | Notes |
|-------|--------|-------|
| No secrets in source code | ✅ Pass | `.env` excluded by `.gitignore`; `.env.example` contains no secrets |
| OpenAPI docs disabled in production | ✅ Pass | `docs_url=None` when `is_development=False` |
| Error responses do not leak stack traces | ✅ Pass | `unhandled_exception_handler` returns opaque 500 |
| Request IDs on all responses | ✅ Pass | `RequestIDMiddleware` attaches `X-Request-ID` |
| CORS origins whitelist | ✅ Pass | `cors_origins` defaults to localhost:3000/3001 only |
| Auth middleware order correct | ✅ Pass | Auth is innermost middleware; CORS is outermost |
| Structured error envelopes | ✅ Pass | All exceptions return `ApiResponse` envelope |

---

## Security Headers (RC2)

The `SecurityHeadersMiddleware` applies the following response headers in all environments:

| Header | Value |
|--------|-------|
| `X-Content-Type-Options` | `nosniff` |
| `X-Frame-Options` | `DENY` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` |
| `X-XSS-Protection` | `1; mode=block` |
| `Permissions-Policy` | `geolocation=(), microphone=(), camera=()` |
| `Strict-Transport-Security` | Enabled in production (`max-age=31536000; includeSubDomains`) |
| `Content-Security-Policy` | Configurable via `SecuritySettings` |

---

## Authentication Architecture

```
Request
  ↓
CORSMiddleware (outermost)
  ↓
TrustedHostMiddleware
  ↓
SecurityHeadersMiddleware
  ↓
RequestIDMiddleware
  ↓
AuthMiddleware (innermost)
  ↓
Router handler (get_current_user dependency)
```

Supported credential schemes:
- `X-API-Key: <key>` (SHA-256 hash comparison)
- `Authorization: Bearer <token>` (SHA-256 hash comparison)
- Composite mode: tries API key first, falls back to Bearer

---

## Dependency Vulnerability Scan (Manual – RC2)

Run before Beta promotion:

```bash
# Python
cd quantlab/services/api
pip install pip-audit
pip-audit --requirement requirements.txt

# Node
cd quantlab
pnpm audit --audit-level high
```

---

*Last updated: 2026-08-29 | QuantLab v0.9.0-rc2*

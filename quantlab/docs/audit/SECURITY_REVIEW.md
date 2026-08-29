# Security Review — QuantLab RC1 → Beta

**Document:** SEC-AUDIT-001  
**Milestone:** M013 – System Architecture & Release Readiness Audit  
**Auditor:** Security Engineer  
**Date:** 2026-08  
**Status:** Final  

---

## 1. Executive Summary

QuantLab's current security posture is appropriate for an internal-only pre-Beta research tool. The most critical gaps — authentication, secrets management, and dependency auditing — are documented in the roadmap as M013 work items. This review validates the existing controls, identifies outstanding risks, and provides remediation guidance before Beta release.

---

## 2. Exception Handling & Error Leakage

### 2.1 Backend Error Handlers

**Finding [SEC-001] ✅ COMPLIANT:** The `unhandled_exception_handler` correctly:
- Logs the full traceback server-side using `logger.error()`
- Returns a safe, opaque 500 message to clients ("An unexpected server error occurred.")
- Never exposes stack traces, file paths, or internal state to the client response

**Finding [SEC-002] ✅ COMPLIANT:** `http_exception_handler` and `validation_exception_handler` follow the same pattern — structured safe envelope, full detail in server logs only.

**Finding [SEC-003] ⚠️ MEDIUM:** `validation_exception_handler` returns field-level validation errors (field names, message types) to clients:
```python
field_errors.append({
    "field": location,
    "message": err["msg"],
    "type": err["type"],
})
```
For public APIs, field enumeration in error responses can aid attackers in schema discovery. For internal Beta use this is acceptable, but should be reviewed before any public-facing deployment.

### 2.2 Frontend Error Handling

**Finding [SEC-004] ✅ COMPLIANT:** `QuantLabApiError` normalises all errors before surfacing them to UI components. Raw `fetch` errors, network stack details, and internal URL paths are not exposed in rendered output.

**Finding [SEC-005] ⚠️ LOW:** `errorFromResponse()` stores the full HTTP response body in `details`:
```typescript
details = typeof json === "object" && json !== null ? json : { raw: json };
```
If the backend inadvertently includes sensitive data in a 4xx/5xx response body, it will be stored in the error object and potentially rendered in the `ApiErrorBoundary`. Add a field allowlist for the details object.

---

## 3. Authentication & Authorisation

**Finding [SEC-006] 🔴 CRITICAL:** There is **no authentication** on any API endpoint. The FastAPI backend accepts all requests without credentials. The frontend `ApiClient` has an `authProvider` interface placeholder but it is never wired to a real auth flow.

**Impact:** Any client with network access to port 8000 can read all research data. For a private development environment this is low risk; for Beta with multiple users or any cloud deployment this is unacceptable.

**Recommendation:** Implement OAuth2 with JWT (as documented in the M013 roadmap). At minimum for Beta:
1. Add API key authentication middleware to FastAPI
2. Restrict `QUANTLAB_CORS_ORIGINS` to known origins only (no wildcard)
3. Wire the `AuthProvider` interface in `ApiClient` to a static API key for internal Beta

### 3.1 CORS Configuration

**Finding [SEC-007] ⚠️ HIGH:** In `app.py`, CORS is configured with `allow_methods=["*"]` and `allow_headers=["*"]`. The default `cors_origins` in `config.py` is `["http://localhost:3000", "http://127.0.0.1:3000"]` which is appropriately restrictive for development.

**Risk:** If `QUANTLAB_CORS_ORIGINS` is ever set to `*` in a deployed environment (common misconfiguration), the wildcard methods/headers become a CORS bypass risk.

**Recommendation:** Restrict `allow_methods` to `["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]` and `allow_headers` to `["Content-Type", "Authorization", "X-Request-ID", "X-API-Key"]`. Never allow `*` origins in staging or production.

---

## 4. Secrets & Configuration

### 4.1 Environment Variable Handling

**Finding [SEC-008] ✅ COMPLIANT:** `.env.example` exists; `.gitignore` should exclude `.env` files. No secrets are hardcoded in source.

**Finding [SEC-009] ⚠️ HIGH:** `.env.example` does not document which variables are secrets vs. non-secrets. There is no indication that `QUANTLAB_DEBUG=false` is the safe production value. A developer may copy `.env.example` verbatim to a deployed environment.

**Recommendation:** Add `# ⚠️ NEVER set to true in production` comments to `QUANTLAB_DEBUG`, and add `# SECRET` annotations to any future credential fields.

**Finding [SEC-010] ⚠️ MEDIUM:** `NEXT_PUBLIC_DATA_SOURCE` and `NEXT_PUBLIC_API_URL` are missing from `.env.example`. Their absence from the canonical template creates a risk that developers use undocumented default values in production builds.

### 4.2 Settings Validation

**Finding [SEC-011] ✅ COMPLIANT:** `Settings` uses Pydantic `BaseSettings` with typed fields, `StrEnum` for environment and log level, and `field_validator` for CORS origins. Invalid environment values will raise at startup rather than silently using incorrect configuration.

### 4.3 Docker Environment Variables

**Finding [SEC-012] ⚠️ MEDIUM:** `docker-compose.yml` inlines `QUANTLAB_ENVIRONMENT=development` and other non-secret configuration directly in the compose file. There is no reference to a `.env` file or Docker secrets mechanism. When `docker-compose.override.yml` is used (present in `infrastructure/`), it is unclear what values it sets.

**Recommendation:** Use `env_file:` directive or Docker secrets for any value that could differ between environments.

---

## 5. Logging

### 5.1 Server-Side Logging

**Finding [SEC-013] ✅ COMPLIANT:** Logging uses `request_id` for correlation and logs method/path. No PII or sensitive data is logged in the existing health endpoints.

**Finding [SEC-014] ⚠️ MEDIUM:** When domain endpoints are added in M013, request body logging must be explicitly disabled or sanitised. The current `logger.warning()` calls log `request.url.path` which is safe, but adding body logging (common during development) would risk leaking sensitive research data to log aggregators.

**Recommendation:** Add a policy in `Engineering_Standards.md` that body logging is prohibited in production. Enforce via a Ruff custom rule or code review checklist item.

### 5.2 Frontend Logging

**Finding [SEC-015] ✅ COMPLIANT:** `logger.ts` is a no-op in production (`NODE_ENV !== "development"`). Request timings, URLs, and parameters are never logged to the browser console in production builds.

---

## 6. Dependency Risks

### 6.1 Python Dependencies

**Finding [SEC-016] 🔴 CRITICAL:** There is **no automated dependency vulnerability scanning** in CI. Neither `pip-audit`, `safety`, nor GitHub Dependabot is configured.

**Affected packages:**
- `fastapi >= 0.115.0`
- `pydantic >= 2.10.0`
- `uvicorn >= 0.32.0`
- `duckdb >= 1.1.3`
- `polars >= 1.18.0`

All are recent major libraries with active security patches.

**Recommendation:** Add `pip-audit` as a CI step:
```yaml
- name: Dependency vulnerability scan
  run: pip install pip-audit && pip-audit
```

### 6.2 Node.js Dependencies

**Finding [SEC-017] 🔴 CRITICAL:** There is **no `pnpm audit`** step in CI. The `package.json` includes `recharts`, `framer-motion`, and `cmdk` — all large dependency trees with transitive dependencies.

**Recommendation:** Add to CI:
```yaml
- name: Security audit
  working-directory: quantlab
  run: pnpm audit --audit-level=high
```

### 6.3 Dependency Version Pinning

**Finding [SEC-018] ⚠️ MEDIUM:** Python packages use `>=` version constraints without upper bounds (e.g., `fastapi>=0.115.0`). A future breaking major version of FastAPI would automatically be used by anyone doing a fresh `pip install` unless the version constraint is updated.

**Recommendation:** For Beta, pin to compatible minor versions using `~=` (compatible release specifier): `fastapi~=0.115.0` allows patch updates but not minor-version surprises.

---

## 7. Request Validation

**Finding [SEC-019] ✅ COMPLIANT:** FastAPI's `RequestValidationError` handler is registered globally and returns structured 422 responses. Pydantic v2 models provide automatic input validation for all request bodies.

**Finding [SEC-020] ⚠️ MEDIUM:** Query parameters on planned list endpoints (e.g., `page`, `page_size`) are not yet validated by Pydantic models because those endpoints don't exist. When implemented, ensure `page_size` has a maximum bound (`le=100`) to prevent unbounded queries.

---

## 8. Security Headers

**Finding [SEC-021] ⚠️ HIGH:** No HTTP security headers are set on API responses:
- Missing: `X-Content-Type-Options: nosniff`
- Missing: `X-Frame-Options: DENY`
- Missing: `Strict-Transport-Security` (HTTPS only)
- Missing: `Content-Security-Policy` (frontend)

**Recommendation:** Add a `SecurityHeadersMiddleware` to FastAPI that sets the above headers for all responses. For the Next.js Studio, add `headers()` configuration in `next.config.ts`.

---

## 9. Security Review Summary

| ID | Severity | Finding | Status |
|----|----------|---------|--------|
| SEC-001 | ✅ Pass | Unhandled exception handler is safe | Compliant |
| SEC-002 | ✅ Pass | HTTP exception handler is safe | Compliant |
| SEC-003 | MEDIUM | Validation errors enumerate field names | Acceptable for Beta |
| SEC-004 | ✅ Pass | Frontend error normalisation | Compliant |
| SEC-005 | LOW | Response body stored in error details | Monitor |
| SEC-006 | 🔴 CRITICAL | No authentication on any endpoint | Must fix before Beta |
| SEC-007 | HIGH | CORS wildcard methods/headers | Fix before Beta |
| SEC-008 | ✅ Pass | No hardcoded secrets | Compliant |
| SEC-009 | HIGH | `.env.example` lacks production safety guidance | Fix before Beta |
| SEC-010 | MEDIUM | Studio env vars missing from `.env.example` | Fix before Beta |
| SEC-011 | ✅ Pass | Settings validated at startup | Compliant |
| SEC-012 | MEDIUM | Docker Compose inlines env vars | Fix for staging |
| SEC-013 | ✅ Pass | Server logs are safe | Compliant |
| SEC-014 | MEDIUM | Body logging policy not documented | Document before Beta |
| SEC-015 | ✅ Pass | Frontend logging is no-op in production | Compliant |
| SEC-016 | 🔴 CRITICAL | No Python dependency vulnerability scanning | Must fix before Beta |
| SEC-017 | 🔴 CRITICAL | No Node.js dependency vulnerability scanning | Must fix before Beta |
| SEC-018 | MEDIUM | Dependency version ranges too open | Fix before Beta |
| SEC-019 | ✅ Pass | Request validation via Pydantic v2 | Compliant |
| SEC-020 | MEDIUM | Query param bounds not yet enforced | Fix when endpoints are built |
| SEC-021 | HIGH | No HTTP security headers | Fix before Beta |

### Pre-Beta Security Gate (Required)

- [ ] SEC-006: Authentication — at minimum API key middleware
- [ ] SEC-016: `pip-audit` in CI
- [ ] SEC-017: `pnpm audit` in CI
- [ ] SEC-007: Restrict CORS methods/headers
- [ ] SEC-021: Add security headers middleware
- [ ] SEC-009: Update `.env.example` with safety annotations

# QuantLab API – Security Hardening (RB-002)

HTTP-layer security hardening for the QuantLab API Beta.
Addresses findings from the M013 security audit.

---

## Package layout

```
quantlab_api/security/
├── __init__.py      Public exports
├── config.py        Strongly-typed SecuritySettings (Pydantic v2)
├── headers.py       Header constants, defaults, and builder
├── cors.py          Configuration-driven CORS utilities
└── middleware.py    SecurityHeadersMiddleware (ASGI)
```

---

## Security headers

All headers are injected by `SecurityHeadersMiddleware` and applied to
**every** response regardless of status code.

| Header | Default value | Purpose |
|---|---|---|
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` | Forces HTTPS. Configurable; can be disabled for reverse-proxy deployments. |
| `X-Content-Type-Options` | `nosniff` | Prevents MIME-sniffing. |
| `X-Frame-Options` | `DENY` | Blocks clickjacking via iframes. |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | Limits referrer information sent cross-origin. |
| `Permissions-Policy` | `camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()` | Disables unused browser features. |
| `Content-Security-Policy` | `default-src 'self'` | Restricts resource loading to same origin. Override via `QUANTLAB_CSP_POLICY`. |
| `Cross-Origin-Opener-Policy` | `same-origin` | Isolates the browsing context. |
| `Cross-Origin-Resource-Policy` | `same-origin` | Prevents cross-origin reads. |
| `Cross-Origin-Embedder-Policy` | `require-corp` | Requires sub-resources to opt in to isolation. Set to `unsafe-none` when embedding third-party assets. |

---

## CORS configuration

The wildcard `*` origin is explicitly rejected at both the validator and
middleware level.

| Setting | Env var | Default |
|---|---|---|
| Allowed origins | `QUANTLAB_ALLOWED_ORIGINS` | `http://localhost:3000,http://127.0.0.1:3000` |
| Allowed methods | `QUANTLAB_ALLOWED_METHODS` | `GET,POST,PUT,PATCH,DELETE,OPTIONS,HEAD` |
| Allowed headers | `QUANTLAB_ALLOWED_HEADERS` | `Authorization,Content-Type,X-Request-ID,X-API-Key,Accept,Origin` |
| Allow credentials | `QUANTLAB_ALLOW_CREDENTIALS` | `true` |
| Pre-flight cache TTL | `QUANTLAB_CORS_MAX_AGE` | `600` (seconds) |

`QUANTLAB_ALLOWED_ORIGINS` accepts either a comma-separated string or a
JSON array.  Invalid or malformed origins are rejected with a warning log
(the value is never echoed in the log).

---

## Configuration reference

All settings are prefixed with `QUANTLAB_` and loaded from the environment
or a `.env` file.

```ini
# Master switch – set false only in local development
QUANTLAB_SECURITY_ENABLED=true

# Security headers bundle
QUANTLAB_SECURITY_HEADERS_ENABLED=true

# HSTS – disable when the reverse proxy sets it upstream
QUANTLAB_HSTS_ENABLED=true

# Explicit CORS origins (no wildcards)
QUANTLAB_ALLOWED_ORIGINS=https://app.quantlab.io,https://staging.quantlab.io

# Allowed CORS methods
QUANTLAB_ALLOWED_METHODS=GET,POST,PUT,PATCH,DELETE,OPTIONS,HEAD

# Allowed CORS request headers
QUANTLAB_ALLOWED_HEADERS=Authorization,Content-Type,X-Request-ID

# Trusted Host filtering
QUANTLAB_TRUSTED_HOSTS=app.quantlab.io,staging.quantlab.io

# Content-Security-Policy override
QUANTLAB_CSP_POLICY=default-src 'self'; img-src 'self' data:

# Cross-Origin-Embedder-Policy: require-corp | unsafe-none | credentialless
QUANTLAB_COEP_POLICY=require-corp

# Pre-flight cache TTL (0–86400 s)
QUANTLAB_CORS_MAX_AGE=600
```

### Typed fields

| Field | Type | Validation |
|---|---|---|
| `security_enabled` | `bool` | — |
| `allowed_origins` | `list[str]` | Wildcard `*` rejected; each must be a valid http/https origin |
| `allowed_methods` | `list[str]` | Comma-separated accepted |
| `allowed_headers` | `list[str]` | Comma-separated accepted |
| `allow_credentials` | `bool` | — |
| `cors_max_age` | `int` | 0 ≤ value ≤ 86400 |
| `trusted_hosts` | `list[str]` | Comma-separated accepted |
| `csp_policy` | `str` | Free-form CSP directive string |
| `hsts_enabled` | `bool` | — |
| `security_headers_enabled` | `bool` | — |
| `coep_policy` | `str` | Must be `require-corp`, `unsafe-none`, or `credentialless` |

---

## Middleware ordering

Starlette's `add_middleware` **prepends** each middleware, so the
registration order in `create_app()` is the reverse of the runtime order.

```
Runtime (request flow):   Registration order in create_app():
─────────────────────     ──────────────────────────────────
1. CORSMiddleware          5. AuthMiddleware            (registered first)
2. TrustedHostMiddleware   4. RequestIDMiddleware
3. SecurityHeaders         3. SecurityHeadersMiddleware
4. RequestIDMiddleware     2. TrustedHostMiddleware
5. AuthMiddleware          1. CORSMiddleware             (registered last)
```

**Do not** change the registration order without updating this table.

---

## Deployment recommendations

### Production checklist

- Set `QUANTLAB_SECURITY_ENABLED=true` (default).
- Set `QUANTLAB_ALLOWED_ORIGINS` to explicit production origins only.
- Set `QUANTLAB_TRUSTED_HOSTS` to your production hostnames.
- Set `QUANTLAB_CSP_POLICY` to the tightest policy compatible with your
  front-end assets.
- Enable HSTS (`QUANTLAB_HSTS_ENABLED=true`) only when the API is
  exclusively served over HTTPS.

### Reverse proxy considerations

#### nginx / Caddy / AWS ALB

When a reverse proxy terminates TLS and sits in front of the API:

1. **HSTS** – Set the header at the proxy and disable it at the API
   (`QUANTLAB_HSTS_ENABLED=false`) to avoid duplicate headers.
2. **CORS** – The proxy must **not** inject `Access-Control-*` headers;
   leave CORS handling entirely to the API middleware.
3. **Trusted hosts** – Set `QUANTLAB_TRUSTED_HOSTS` to the internal
   hostnames the proxy forwards to (e.g. `app.quantlab.io,localhost`).
4. **X-Forwarded-For / X-Real-IP** – Configure `uvicorn` with
   `--proxy-headers` and set `QUANTLAB_TRUSTED_HOSTS` appropriately so
   Starlette's `TrustedHostMiddleware` sees the correct host.

#### Docker / Kubernetes

```yaml
# docker-compose example
environment:
  QUANTLAB_SECURITY_ENABLED: "true"
  QUANTLAB_HSTS_ENABLED: "false"       # set by ingress controller
  QUANTLAB_ALLOWED_ORIGINS: "https://app.quantlab.io"
  QUANTLAB_TRUSTED_HOSTS: "api,localhost"
  QUANTLAB_CSP_POLICY: "default-src 'self'"
  QUANTLAB_COEP_POLICY: "require-corp"
```

#### COEP guidance

`Cross-Origin-Embedder-Policy: require-corp` enables cross-origin isolation,
which is required for `SharedArrayBuffer` and high-resolution timers.  If you
embed third-party resources (fonts, analytics, etc.) that do not send a
`Cross-Origin-Resource-Policy` response header, set `QUANTLAB_COEP_POLICY=unsafe-none`
until those resources are updated.

---

## Testing

Run the security test suite:

```bash
# Unit tests only
pytest tests/unit/security/ -v

# Integration tests only
pytest tests/integration/test_security.py -v -m integration

# Full suite with coverage
pytest tests/ --cov=src --cov-report=term-missing
```

### CI gate

The `security-headers-gate` CI job (defined in `.github/workflows/ci.yml`)
runs `tests/integration/test_security.py` as a blocking gate after
`test-backend`.  The `ci-gate` job fails if this job does not succeed.

Verified headers in the CI gate:

- `X-Content-Type-Options`
- `X-Frame-Options`
- `Referrer-Policy`
- `Permissions-Policy`
- `Content-Security-Policy`
- `Cross-Origin-Opener-Policy`
- `Cross-Origin-Resource-Policy`
- `Cross-Origin-Embedder-Policy`
- `Strict-Transport-Security` (when `QUANTLAB_HSTS_ENABLED=true`)

---

## Security violations logging

CORS origin rejections and trusted-host rejections are logged at `WARNING`
level via the `quantlab_api.security.cors` and Starlette loggers
respectively.  **No secret values, credentials, or raw origin strings are
ever included in log output.**

---

## Scope

This package implements **HTTP-layer hardening only**.  The following are
explicitly out of scope per RB-002:

- WAF (Web Application Firewall)
- Rate limiting
- OAuth / OpenID Connect
- TLS certificate management

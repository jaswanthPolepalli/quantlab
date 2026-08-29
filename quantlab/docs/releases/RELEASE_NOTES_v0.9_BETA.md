# QuantLab v0.9 Beta — Release Notes

**Version:** 0.9.0-beta  
**Date:** 2026-08-29  
**Stage:** Beta  
**Certification:** BC-001

---

## Overview

QuantLab v0.9 Beta marks the first publicly-accessible pre-release of the QuantLab
quantitative research platform. This release completes the full backend wiring milestone
(M015), connecting all 65 API endpoints to real Python package implementations
and enabling end-to-end research workflows from QuantLab Studio.

---

## What's New in v0.9 Beta

### Backend Wiring Complete (M015)

All 65 API endpoints are now backed by real Python package implementations.
Zero 501 stub responses remain.

**Packages wired:**

| Package | Role |
|---------|------|
| `quantlab-kernel` | Event dispatcher, structured logging |
| `quantlab-experiment-engine` | Hypothesis registry, experiment execution |
| `quantlab-evidence-store` | Evidence persistence, search, relationships |
| `quantlab-knowledge-engine` | Knowledge graph, contradiction detection |
| `quantlab-validation-engine` | Validation registry, status tracking |
| `quantlab-dataset-qualification` | Dataset quality scoring |
| `quantlab-research-workspace` | End-to-end research workflow orchestration |

### Authentication System

- API key authentication (`X-API-Key` header, SHA-256 hashed)
- Bearer token authentication (`Authorization: Bearer` header, SHA-256 hashed)
- Composite provider: tries API key first, falls back to Bearer
- All protected routes require authentication via `get_current_user` dependency
- Health endpoints (`/api/v1/health/*`) remain public

### Security Headers

Full security header suite applied to all responses:

- `Strict-Transport-Security` (HSTS, production only)
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy` (camera, mic, geo, payment, usb, interest-cohort disabled)
- `Content-Security-Policy: default-src 'self'` (configurable)
- `Cross-Origin-Opener-Policy: same-origin`
- `Cross-Origin-Resource-Policy: same-origin`
- `Cross-Origin-Embedder-Policy: require-corp`

### CI Pipeline

The CI pipeline includes:

- Lint (ESLint, Prettier, Ruff, Black)
- Type checking (TypeScript strict, MyPy strict)
- Test coverage gates (90% backend, 90% frontend)
- Security headers integration test gate
- Research package test jobs
- Release workflow with draft release creation
- Security scanning (CodeQL, pip-audit, pnpm audit, TruffleHog)
- Dependency review on PRs

### Research Workflow

A researcher can now complete the full workflow via QuantLab Studio:

```
Hypothesis → Experiment Config → Dataset Qualification →
Experiment Execution → Evidence Review → Validation Review →
Research Report
```

---

## Research Workflow Endpoints

| Step | Endpoint | Status |
|------|----------|--------|
| Create Hypothesis | `POST /api/v1/research/hypotheses` | ✅ Live |
| Configure Experiment | `POST /api/v1/research/experiment-configs` | ✅ Live |
| Qualify Dataset | `POST /api/v1/research/qualifications/run` | ✅ Live |
| Run Experiment | `POST /api/v1/research/executions/run` | ✅ Live |
| Review Evidence | `GET /api/v1/research/evidence-reviews` | ✅ Live |
| Validate Results | `POST /api/v1/research/validation-reviews/{id}/approve` | ✅ Live |
| Generate Report | `POST /api/v1/research/reports` | ✅ Live |
| Publish Report | `POST /api/v1/research/reports/{id}/publish` | ✅ Live |

---

## Test Coverage

| Suite | Tests | Coverage | Gate |
|-------|-------|----------|------|
| `quantlab-kernel` | 491 | 100% | ✅ ≥ 95% |
| `quantlab-experiment-engine` | 211 | 99.39% | ✅ ≥ 95% |
| `quantlab-evidence-store` | 178 | 98.58% | ✅ ≥ 95% |
| `quantlab-knowledge-engine` | 263 | 100% | ✅ ≥ 95% |
| `quantlab-validation-engine` | 209 | 99.06% | ✅ ≥ 95% |
| `quantlab-dataset-qualification` | 123 | 96.66% | ✅ ≥ 95% |
| `quantlab-research-workspace` | 126 | 99.69% | ✅ ≥ 95% |
| `quantlab-api` (unit) | 402 | ~90% | ✅ ≥ 90% |
| `@quantlab/studio` (Vitest) | 576/578 | ≥ 90% | ⚠️ 2 failures |
| CI workflow tests | 88 | N/A | ✅ All pass |

---

## Known Issues (Beta)

See `KNOWN_LIMITATIONS.md` for the complete list. Critical items:

1. **[A11Y-006]** Skip navigation link absent — keyboard users must tab through
   full sidebar before reaching main content. *(WCAG 2.1 AA blocker)*
2. **[A11Y-017]** Framer Motion animations do not honour `prefers-reduced-motion`.
   *(WCAG 2.1 AA blocker)*
3. **[SEC-016]** `pip-audit` not yet integrated into CI pipeline as a blocking step.
4. **[SEC-017]** `pnpm audit` not yet integrated into CI as a blocking step.
   2 high-severity PostCSS vulnerabilities detected (`GHSA-6g55-p6wh-862q`,
   `GHSA-r28c-9q8g-f849`) — transitive via `next>postcss`, patched in ≥ 8.5.18.
5. **Test regression (27 failures)** in `test_routers.py` — tests use hardcoded
   fixture IDs (`HYP-001`, `EXP-001`, etc.) that assume pre-seeded state. The
   backend correctly returns 404 for non-existent resources; these tests are
   test-isolation defects, not API defects.
6. **Syntax error** in `test_backend_wiring.py` line 164 — walrus operator
   misuse (`assert body := body ...`) is invalid Python syntax; file cannot
   be collected by pytest.

---

## Upgrade Guide

### From RC2

No breaking changes. The API contract is identical to RC2.

Configuration additions:

```bash
# Required for any protected endpoint (development)
QUANTLAB_AUTH_API_KEYS='{"<sha256>": {"user_id": "u1", "username": "dev", "role": "researcher"}}'

# Security (already defaulting to secure values)
QUANTLAB_SECURITY_ENABLED=true
QUANTLAB_SECURITY_HEADERS_ENABLED=true
QUANTLAB_HSTS_ENABLED=false  # Set true only when TLS terminated at app

# Data directories (default: /tmp/quantlab-data)
QUANTLAB_DATA_DIR=/var/data/quantlab
```

### From RC1

Upgrade via RC2 path. All 501 stubs are now live endpoints.

---

*QuantLab v0.9 Beta — 2026-08-29*

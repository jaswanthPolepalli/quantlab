# Release Checklist — QuantLab Beta

**Document:** RELEASE-CHECKLIST-001  
**Milestone:** M013 – Release Readiness Audit  
**Target Release:** Beta (post-RC1)  
**Date:** 2026-08  
**Status:** In Progress  

---

## How to Use This Checklist

Each item must be verified and signed off by the responsible owner before Beta release. Items marked 🔴 are blocking — Beta cannot be released without them. Items marked ⚠️ are strongly recommended. Items marked ✅ are already passing.

---

## 1. Tests

| # | Check | Owner | Status | Notes |
|---|-------|-------|--------|-------|
| 1.1 | All Python package test suites pass at ≥95% coverage | QA | ✅ Pass | CI enforces per-package |
| 1.2 | FastAPI backend tests pass at ≥85% coverage | QA | ✅ Pass | CI enforces 85% |
| 1.3 | Studio (Vitest) tests pass | QA | ✅ Pass | 10 test files |
| 1.4 | Studio coverage floor ≥75% enforced in CI | QA | 🔴 MISSING | Add `coverageThreshold` to `vitest.config.ts` and CI |
| 1.5 | Research program RP-001 end-to-end tests pass | QA | ⚠️ Verify | Run `research-programs/RP-001/run_tests.sh` |
| 1.6 | No skipped or xfail tests without documented justification | QA | ⚠️ Audit | Check `pytest.ini` and test files |
| 1.7 | No flaky tests (< 1% failure rate over 10 runs) | QA | ⚠️ Verify | Run CI suite 3× and compare |
| 1.8 | Integration tests cover health endpoints (both liveness and readiness) | QA | ✅ Pass | `test_health.py` present |
| 1.9 | Web app (`apps/web`) tests pass | QA | ✅ Pass | CI includes `test-web` job |

---

## 2. Coverage

| # | Check | Owner | Status | Notes |
|---|-------|-------|--------|-------|
| 2.1 | `quantlab-kernel`: ≥95% coverage | QA | ✅ Pass | CI enforces |
| 2.2 | `quantlab-data-loader`: ≥95% coverage | QA | ✅ Pass | CI enforces |
| 2.3 | `quantlab-features`: ≥95% coverage | QA | ✅ Pass | CI enforces |
| 2.4 | `quantlab-reporting`: ≥95% coverage | QA | ✅ Pass | CI enforces |
| 2.5 | `quantlab-dataset-qualification`: ≥95% coverage | QA | ✅ Pass | CI enforces |
| 2.6 | `quantlab-experiment-engine`: ≥95% coverage | QA | ✅ Pass | CI enforces |
| 2.7 | `quantlab-evidence-store`: ≥95% coverage | QA | ✅ Pass | CI enforces |
| 2.8 | `quantlab-knowledge-engine`: ≥95% coverage | QA | ✅ Pass | CI enforces |
| 2.9 | `quantlab-validation-engine`: ≥95% coverage | QA | ✅ Pass | CI enforces |
| 2.10 | `quantlab-research-workspace`: ≥95% coverage | QA | ✅ Pass | CI enforces |
| 2.11 | `quantlab-api` (FastAPI): ≥85% coverage | QA | 🔴 ALIGN | release.yml uses 70%; align to 85% |
| 2.12 | Studio (Vitest): ≥75% coverage | QA | 🔴 MISSING | No floor set in CI |

---

## 3. Lint & Formatting

| # | Check | Owner | Status | Notes |
|---|-------|-------|--------|-------|
| 3.1 | ESLint: zero errors on Studio | Engineering | ✅ Pass | CI enforces |
| 3.2 | ESLint: zero errors on Web | Engineering | ✅ Pass | CI enforces |
| 3.3 | Prettier: zero diff on all TS/TSX/JSON/MD | Engineering | ✅ Pass | CI enforces |
| 3.4 | Ruff: zero errors on API service | Engineering | ✅ Pass | CI enforces |
| 3.5 | Black: zero diff on API service | Engineering | ✅ Pass | CI enforces |
| 3.6 | Ruff: zero errors on all Python packages | Engineering | ⚠️ Verify | Not in main CI — only API |
| 3.7 | MyPy strict: zero errors on API service | Engineering | ✅ Pass | CI enforces |
| 3.8 | MyPy strict: zero errors on all Python packages | Engineering | ⚠️ Verify | Not in main CI — only API |

---

## 4. Type Safety

| # | Check | Owner | Status | Notes |
|---|-------|-------|--------|-------|
| 4.1 | TypeScript strict: zero errors on Studio | Engineering | ✅ Pass | CI enforces |
| 4.2 | TypeScript strict: zero errors on Web | Engineering | ✅ Pass | CI enforces |
| 4.3 | MyPy strict: zero errors on all Python packages | Engineering | ⚠️ Verify | Package-local; not enforced in main CI |

---

## 5. Security

| # | Check | Owner | Status | Notes |
|---|-------|-------|--------|-------|
| 5.1 | `pip-audit` passes with zero HIGH/CRITICAL vulnerabilities | Security | 🔴 MISSING | Not in CI |
| 5.2 | `pnpm audit` passes with zero HIGH/CRITICAL vulnerabilities | Security | 🔴 MISSING | Not in CI |
| 5.3 | No secrets in source code or git history | Security | ✅ Pass | `.env` excluded by `.gitignore` |
| 5.4 | API authentication in place (minimum: API key middleware) | Security | 🔴 MISSING | No auth implemented |
| 5.5 | CORS `allow_methods` and `allow_headers` restricted to explicit lists | Security | 🔴 MISSING | Currently `*` |
| 5.6 | Security headers middleware added to FastAPI | Security | 🔴 MISSING | Not implemented |
| 5.7 | `QUANTLAB_DEBUG=false` in all non-development environments | Security | ⚠️ Verify | Set in `.env.example`; verify deploys |
| 5.8 | OpenAPI docs disabled in production (`docs_url=None`) | Security | ✅ Pass | `is_development` gate in `app.py` |
| 5.9 | Error responses do not leak stack traces | Security | ✅ Pass | `unhandled_exception_handler` is safe |
| 5.10 | Python dependency versions use `~=` compatible release specifiers | Security | ⚠️ Deferred | Current `>=` is acceptable for Beta |

---

## 6. CI Pipeline

| # | Check | Owner | Status | Notes |
|---|-------|-------|--------|-------|
| 6.1 | All CI jobs pass on `main` branch | DevOps | ✅ Pass | CI gate job checks all |
| 6.2 | PR checks workflow runs on every pull request | DevOps | ✅ Pass | `pr-checks.yml` |
| 6.3 | Release workflow triggers on `vX.Y.Z` tags | DevOps | ✅ Pass | `release.yml` |
| 6.4 | Coverage floor aligned between CI and release workflows | DevOps | 🔴 MISALIGN | CI: 85%, release: 70% — fix release.yml |
| 6.5 | Monorepo Python packages tested in CI (all 10 packages) | DevOps | ✅ Pass | `test-pipeline` + `test-research-packages` |
| 6.6 | Python package tests run with `--cov-fail-under=95` | DevOps | ⚠️ Partial | `test-pipeline` enforces it; `release.yml` does not |
| 6.7 | `pip-audit` step in CI | DevOps | 🔴 MISSING | Not present |
| 6.8 | `pnpm audit` step in CI | DevOps | 🔴 MISSING | Not present |
| 6.9 | CI concurrency groups prevent redundant runs | DevOps | ✅ Pass | Configured in all workflows |
| 6.10 | Workflow secrets are not hardcoded | DevOps | ✅ Pass | No credentials in workflow files |
| 6.11 | GitHub Release is created as draft (not auto-published) | DevOps | ✅ Pass | `draft: true` in release.yml |

---

## 7. Documentation

| # | Check | Owner | Status | Notes |
|---|-------|-------|--------|-------|
| 7.1 | `README.md` reflects RC1 → Beta state (not M003) | Docs | 🔴 STALE | Milestone badge still shows M003 |
| 7.2 | `docs/architecture.md` reflects Studio as primary frontend | Docs | ⚠️ Partial | Generally current |
| 7.3 | `docs/api-reference.md` documents all planned M013 endpoints | Docs | ⚠️ Partial | Planned endpoints listed but shapes undefined |
| 7.4 | `docs/development.md` matches current setup flow | Docs | ✅ Pass | Generally accurate |
| 7.5 | `docs/contributing.md` up to date | Docs | ✅ Pass | Complete and accurate |
| 7.6 | Each Python package has a `README.md` | Docs | ✅ Pass | All packages have READMEs |
| 7.7 | `CHANGELOG.md` updated with RC1 → Beta changes | Docs | ⚠️ Verify | Exists at workspace root; verify content |
| 7.8 | Onboarding guide (`docs/onboarding.md`) is current | Docs | ⚠️ Verify | File exists; content not reviewed |
| 7.9 | `ARCHITECTURE_REVIEW.md` audit report generated | Docs | ✅ Done | This milestone |
| 7.10 | `PERFORMANCE_REPORT.md` generated | Docs | ✅ Done | This milestone |
| 7.11 | `SECURITY_REVIEW.md` generated | Docs | ✅ Done | This milestone |
| 7.12 | `ACCESSIBILITY_REVIEW.md` generated | Docs | ✅ Done | This milestone |
| 7.13 | `API_CONTRACT_REVIEW.md` generated | Docs | ✅ Done | This milestone |
| 7.14 | `TECHNICAL_DEBT.md` created | Docs | ✅ Done | This milestone |

---

## 8. Performance

| # | Check | Owner | Status | Notes |
|---|-------|-------|--------|-------|
| 8.1 | FastAPI cold start < 2 s | Performance | ✅ Pass | Health-only server starts fast |
| 8.2 | Studio first-load JS < 350 KB gzipped | Performance | ⚠️ Verify | Run `next build` and check bundle analysis |
| 8.3 | Recharts lazy-loaded for non-dashboard routes | Performance | ⚠️ TODO | Static import currently |
| 8.4 | TanStack Query `staleTime` configured for dashboard widgets | Performance | ⚠️ TODO | Currently using defaults |
| 8.5 | Evidence store tested with 500-file corpus | Performance | ⚠️ TODO | No performance test exists |
| 8.6 | Knowledge graph tested with 50-node corpus | Performance | ⚠️ TODO | No benchmark exists |

---

## 9. Accessibility

| # | Check | Owner | Status | Notes |
|---|-------|-------|--------|-------|
| 9.1 | Skip navigation link present in `AppShell.tsx` | A11Y | 🔴 MISSING | See A11Y-006 |
| 9.2 | `prefers-reduced-motion` honoured by Framer Motion | A11Y | 🔴 MISSING | See A11Y-017 |
| 9.3 | `lang="en"` present on `<html>` element | A11Y | ✅ Pass | Verified in `layout.tsx` |
| 9.4 | ARIA landmark regions: `aria-label` on nav ✅; `role="banner"` on TopBar missing | A11Y | ⚠️ Partial | Add `role="banner"` to TopBar |
| 9.5 | All icon-only buttons have `aria-label` | A11Y | ⚠️ Audit | See A11Y-003 |
| 9.6 | Focus managed after route changes | A11Y | ⚠️ TODO | See A11Y-008 |
| 9.7 | Chart components have `role="img"` and `aria-label` | A11Y | ⚠️ TODO | See A11Y-016 |
| 9.8 | Colour contrast: `text-tertiary` verified ≥ 4.5:1 | A11Y | ⚠️ Verify | Run axe-core audit |

---

## 10. Architecture & Code Quality

| # | Check | Owner | Status | Notes |
|---|-------|-------|--------|-------|
| 10.1 | `quantlab-api` Python version aligned to ≥3.13 | Engineering | 🔴 MISALIGN | CRITICAL-001 |
| 10.2 | CI/release coverage threshold aligned (both 85%) | Engineering | 🔴 MISALIGN | HIGH-003 |
| 10.3 | `AppShell.tsx` notifications routed through adapter | Engineering | ⚠️ MEDIUM | MEDIUM-002 |
| 10.4 | `components/charts/` empty directory removed | Engineering | ⚠️ LOW | LOW-003 |
| 10.5 | Docker Compose includes Studio service (port 3001) | DevOps | ⚠️ MEDIUM | MEDIUM-004 |
| 10.6 | `.env.example` includes `NEXT_PUBLIC_DATA_SOURCE` | Engineering | ⚠️ MEDIUM | MEDIUM-005 |
| 10.7 | Backend adapters return 501 stubs (not network errors) | Engineering | 🔴 MISSING | HIGH-002 |

---

## Beta Release Gate Summary

### 🔴 Blocking Items (must fix before Beta)

1. No authentication on any API endpoint (SEC-006)
2. No dependency vulnerability scanning in CI (SEC-016, SEC-017)
3. Studio coverage floor missing in CI (item 1.4 / 2.12)
4. Coverage threshold misaligned in release.yml (item 6.4 / 2.11)
5. Security headers not set (SEC-021)
6. CORS methods/headers not restricted (SEC-007)
7. `quantlab-api` Python version target wrong (CRITICAL-001)
8. README milestone badge stale (item 7.1)
9. Skip navigation link missing (A11Y-006)
10. Reduced motion support missing (A11Y-017)
11. ~~`lang="en"` missing~~ — ✅ Already present in `layout.tsx` (verified)
12. ARIA `role="banner"` missing on TopBar; Sidebar nav already has `aria-label` (A11Y-018 partial)
13. Backend adapters crash in BACKEND mode (HIGH-002)

### ⚠️ Strongly Recommended Before Beta

- Restrict CORS methods and headers
- Add `pip-audit` and `pnpm audit` to CI
- Route notifications through adapter (MEDIUM-002)
- Add focus management after route changes (A11Y-008)
- Set `staleTime` on TanStack Query hooks
- Lazy-load Recharts for non-dashboard routes
- Update `.env.example` with Studio env vars

---

**Sign-off Required From:** Engineering Lead, QA Lead, Security Lead, Accessibility Lead, DevOps Lead

| Role | Name | Date | Signature |
|------|------|------|-----------|
| Engineering Lead | | | |
| QA Lead | | | |
| Security Lead | | | |
| Accessibility Lead | | | |
| DevOps Lead | | | |

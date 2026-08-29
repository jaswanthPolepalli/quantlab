# M013 Audit Reports — Index

**Milestone:** M013 – System Architecture & Release Readiness Audit  
**Date:** 2026-08  
**Status:** Complete  

This directory contains all audit deliverables for the QuantLab RC1 → Beta release readiness review.

---

## Deliverables

| Report | Description | Critical Issues |
|--------|-------------|----------------|
| [ARCHITECTURE_REVIEW.md](./ARCHITECTURE_REVIEW.md) | Package boundaries, dependency graph, naming, layering | 1 Critical, 3 High |
| [PERFORMANCE_REPORT.md](./PERFORMANCE_REPORT.md) | Backend/frontend performance budgets and recommendations | 8 findings |
| [SECURITY_REVIEW.md](./SECURITY_REVIEW.md) | Auth, secrets, headers, deps, error leakage | 3 Critical, 2 High |
| [ACCESSIBILITY_REVIEW.md](./ACCESSIBILITY_REVIEW.md) | WCAG AA audit, ARIA, keyboard, reduced motion | 2 Critical, 3 High |
| [TEST_REVIEW.md](./TEST_REVIEW.md) | Coverage, missing scenarios, flaky tests | 1 Critical, 1 High |
| [API_CONTRACT_REVIEW.md](./API_CONTRACT_REVIEW.md) | Frontend adapter vs. backend contract analysis | 2 Critical, 3 High |
| [RELEASE_CHECKLIST.md](./RELEASE_CHECKLIST.md) | Go/no-go checklist for Beta release | 13 Blocking Items |
| [TECHNICAL_DEBT.md](./TECHNICAL_DEBT.md) | Full technical debt register (18 items) | 3 Critical, 4 High |
| [UPDATED_ROADMAP.md](./UPDATED_ROADMAP.md) | Roadmap analysis, reordering, ROI recommendations | — |

---

## Beta Release Gate Summary

### 🔴 Must Fix Before Beta (13 items)

| # | Item | Report | Effort |
|---|------|--------|--------|
| 1 | `quantlab-api` Python version target `>=3.12` → `>=3.13` | ARCH / DEBT-001 | 15 min |
| 2 | Release workflow coverage threshold: 70% → 85% | ARCH / DEBT-002 | 5 min |
| 3 | Backend adapters return network errors in BACKEND mode | ARCH / DEBT-003 | 4 hrs |
| 4 | No authentication on any API endpoint | SEC-006 | 1 day |
| 5 | No Python dependency vulnerability scanning (`pip-audit`) | SEC-016 | 1 hr |
| 6 | No Node.js dependency vulnerability scanning (`pnpm audit`) | SEC-017 | 1 hr |
| 7 | No HTTP security headers middleware | SEC-021 | 2 hrs |
| 8 | CORS `allow_methods/headers` using `*` wildcard | SEC-007 | 30 min |
| 9 | Studio Vitest coverage floor not enforced in CI | TEST-003 / DEBT-005 | 30 min |
| 10 | Skip navigation link missing (`AppShell.tsx`) | A11Y-006 | 30 min |
| 11 | `prefers-reduced-motion` not honoured by Framer Motion | A11Y-017 | 2 hrs |
| 12 | ~~`lang="en"` missing on `<html>`~~ — ✅ **already present** in `layout.tsx` | A11Y-013 | — |
| 13 | ARIA `role="banner"` missing on TopBar (nav `aria-label` already present in Sidebar) | A11Y-018 | 30 min |

**Total estimated effort for blocking items: ~2.5 engineering days** (lang fix already done)

---

## Quick Fix Order (Optimised for Speed)

Run these in order — each is independent:

```
1. lang="en" on <html>                    ✅ DONE  → already in layout.tsx
2. coverage threshold misalign in release  (5 min)   → release.yml  
3. Python version target in api pyproject  (15 min)  → services/api/pyproject.toml
4. Skip nav link                           (30 min)  → AppShell.tsx
5. Vitest coverage floor in vitest.config  (30 min)  → vitest.config.ts + ci.yml
6. CORS restriction                        (30 min)  → app.py
7. ARIA landmarks                          (1 hr)    → AppShell.tsx, Sidebar.tsx, TopBar.tsx
8. Reduced motion support                  (2 hrs)   → AppShell.tsx + globals.css
9. Security headers middleware             (2 hrs)   → middleware/security_headers.py
10. pip-audit + pnpm audit in CI           (2 hrs)   → ci.yml
11. Backend 501 stubs                      (4 hrs)   → services/api/routers/
12. API key authentication                 (1 day)   → services/api/middleware/
```

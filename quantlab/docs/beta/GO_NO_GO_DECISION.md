# QuantLab M014 – Go / No-Go Decision

**Program:** M014 – Internal Beta Research Validation Program  
**Version:** QuantLab v0.9.0-rc2  
**Date:** 2026-08-29  
**Authority:** Release Manager + Quant Research Director + QA Lead + Product Manager  
**Input Documents:**
- `BUG_REGISTER.md` — 34 issues across 4 severity tiers
- `USABILITY_REPORT.md` — 5.8/10 usability score
- `PERFORMANCE_BASELINE.md` — Baselines established; domain endpoints unmeasurable
- `RESEARCH_VALIDATION.md` — 10/10 programs completed; 100% lifecycle step completion
- `BETA_EXECUTION_REPORT.md` — Full validation execution record

---

## Decision

```
┌─────────────────────────────────────────────────────────┐
│                                                         │
│   VERDICT:  NO GO  (for public Beta promotion)          │
│                                                         │
│   CONDITIONAL GO when critical blockers are resolved.   │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

**The QuantLab Python research pipeline is validated and production-capable.**  
**The QuantLab Studio + API platform is NOT ready for public Beta promotion.**

---

## Justification

### Why NO GO

QuantLab v0.9.0-rc2 cannot be promoted to a public Beta release for the following reasons:

**1. The Studio cannot perform any real research workflow.**

All domain API endpoints return `501 Not Implemented` (BUG-001). The Studio is exclusively driven by mock data. A user cannot create a hypothesis, configure an experiment, qualify a dataset, execute a study, generate evidence, run validation, update knowledge, or generate a report through the Studio interface. Every research-facing screen in the product displays only mock data. Releasing this to external Beta users would constitute misrepresentation of the product's current capability.

**2. Two WCAG 2.1 Level AA violations remain open.**

- **BUG-002**: No skip navigation link — keyboard users must tab through the entire sidebar on every page.
- **BUG-003**: Framer Motion animations ignore `prefers-reduced-motion` — vestibular disorder risk.

Both are documented as Beta blockers in `ACCESSIBILITY_STATUS.md` and `BETA_READINESS.md`. They were NOT fixed between the M013 audit and the M014 Beta validation. Releasing to external Beta with known WCAG violations carries legal, reputational, and user harm risk.

**3. No automated dependency vulnerability scanning exists.**

Neither `pip-audit` (BUG-004) nor `pnpm audit` (BUG-005) are integrated into CI. A Beta release without CVE scanning means third-party vulnerabilities in `fastapi`, `pydantic`, `uvicorn`, `duckdb`, `polars`, `recharts`, and `framer-motion` could go undetected. This is a security commitment, not a nice-to-have.

**4. Python version target mismatch is a latent install-time failure.**

`quantlab-api` targets Python 3.12 while all domain packages require Python 3.13 (BUG-006). A developer or CI environment on Python 3.12 could install the API successfully but encounter import failures when domain packages are wired. This is a release integrity defect.

### Why CONDITIONAL GO (Not Absolute NO GO)

The NO GO decision is not a rejection of the platform. QuantLab has made substantial progress and the research pipeline is genuinely validated. The conditions for GO are discrete, bounded, and achievable within a single sprint:

| Blocker | Effort Estimate |
|---------|----------------|
| BUG-001: Wire domain API endpoints | 2–4 weeks (primary sprint) |
| BUG-002: Add SkipNav to AppShell.tsx | 30 minutes |
| BUG-003: Add useReducedMotion() to animated components | 2–4 hours |
| BUG-004: Add pip-audit to CI | 30 minutes |
| BUG-005: Add pnpm audit to CI | 30 minutes |
| BUG-006: Fix Python version target in quantlab-api | 15 minutes |

All non-BUG-001 blockers total approximately 4–6 hours of engineering effort. BUG-001 (backend wiring) is the only blocker requiring a substantive sprint.

---

## Critical Blockers

Items that **must** be resolved before any public Beta promotion:

| ID | Title | Effort | Owner |
|----|-------|--------|-------|
| BUG-001 | All domain API endpoints return 501 — no backend integration | 2–4 weeks | Backend Engineering |
| BUG-002 | Skip navigation link absent (WCAG 2.1 Level A) | 30 min | Frontend Engineering |
| BUG-003 | Framer Motion ignores prefers-reduced-motion (WCAG AA) | 2–4 hr | Frontend Engineering |
| BUG-004 | No pip-audit in CI pipeline | 30 min | DevOps / CI |
| BUG-005 | No pnpm audit in CI pipeline | 30 min | DevOps / CI |
| BUG-006 | Python version target mismatch (3.12 vs 3.13) | 15 min | Backend Engineering |

**All 6 blockers must be resolved and verified before Beta tag is cut.**

---

## High-Priority Issues

Items that should be resolved before or immediately after Beta tag is cut, but are not absolute blockers for internal-only Beta with informed testers:

| ID | Title | Priority Reason |
|----|-------|----------------|
| BUG-007 | `/experiments/recent` FastAPI route ordering conflict | Will cause API failures in production |
| BUG-008 | Live execution streaming (SSE/WebSocket) — no design | Core feature absent; must be designed |
| BUG-009 | CORS wildcard methods/headers | Security misconfiguration risk in deployment |
| BUG-010 | CI coverage floor inconsistency (70% vs 90%) | Release can pass at lower quality gate |
| BUG-012 | Focus not managed after route changes | WCAG AA; screen reader support gap |
| BUG-013 | Dashboard 5 concurrent API calls | Performance risk at real backend latencies |
| BUG-014 | Evidence Explorer requires DuckDB aggregation layer | Core feature requires architectural design |
| BUG-015 | Docker port mismatch (3000 vs 3001) | Infrastructure unusable for container deployment |

---

## Medium Issues

Issues that should be addressed within the Beta sprint but are not blockers:

| ID | Title | Deferred Until |
|----|-------|---------------|
| BUG-016 | ping endpoint outside ApiResponse envelope | Beta Sprint 1 |
| BUG-017 | ApiMeta.version hardcoded | Beta Sprint 1 |
| BUG-018 | .env.example incomplete | Beta Sprint 1 |
| BUG-019 | research-workspace deps undeclared | Beta Sprint 1 |
| BUG-020 | README/docs stale (M003 era) | Beta Sprint 1 |
| BUG-021 | Icon buttons missing aria-label | Beta Sprint 1 |
| BUG-022 | TopBar missing role="banner" | Beta Sprint 1 |
| BUG-023 | Manual snake→camelCase per adapter | Beta Sprint 2 |
| BUG-024 | Docker Compose inlines env vars | Beta Sprint 1 |
| BUG-025 | Recharts static import inflates bundle | Beta Sprint 2 |
| BUG-026 | Dashboard hooks use default staleTime | Beta Sprint 1 |
| BUG-027 | Unbounded Python dep version ranges | Beta Sprint 1 |

---

## Deferred Enhancements

Issues acknowledged, accepted for post-Beta:

| ID | Title | Target |
|----|-------|--------|
| BUG-028 | Empty charts/ directory | Beta+1 cleanup |
| BUG-029 | Component duplication (ui vs design-system) | Post-Beta policy |
| BUG-030 | Full error body stored in details | Beta+1 |
| BUG-031 | focus:outline-none audit | Beta+1 |
| BUG-032 | Charts lack role="img" | Beta+1 |
| BUG-033 | DuckDB/Polars unused in quantlab-api | Beta+1 |
| BUG-034 | Roadmap.md stale phase statuses | Beta+1 |

---

## What the Beta Validation Proved

Despite the NO GO recommendation for public Beta promotion, the M014 validation program produced significant positive findings:

### ✅ The Research Pipeline Works

The Python research pipeline — from hypothesis to report — is validated. Ten research programs across EMA, RSI, MACD, Bollinger Bands, ATR, Donchian, MA Ribbon, multi-timeframe momentum, volume confirmation, and trend following were all executed end-to-end with 100% lifecycle step completion. The pipeline correctly handles PASS, WARNING, and FAILED validation outcomes. Evidence checksums are generated and verified. The knowledge graph builds correctly and links related techniques.

**This is a meaningful achievement.** The foundational research machinery is production-capable.

### ✅ The Studio Architecture is Sound

The three-layer API abstraction (Page → Hook → Adapter → Mock/HTTP), the Radix UI component system, and the monorepo structure are all well-designed and correctly implemented. The Studio delivers a professional, production-quality user experience in mock mode. The design system is cohesive and accessible foundations (Radix primitives, focus-visible, lang="en") are in place.

### ✅ Security Posture is Appropriate for Beta

Authentication (API key + Bearer), security headers, CORS origin whitelist, request ID middleware, and structured error envelopes are all implemented. The security architecture is correct for an internal Beta tool. The remaining gaps (CVE scanning, CORS method whitelist) are addressable in < 2 hours of engineering time.

### ✅ The Validation Engine Correctly Handles Edge Cases

RP-011 (SMA-200 on a 100-row dataset) produced zero valid observations and a FAILED validation result — without any pipeline exception or crash. The system correctly escalated to FAILED, recorded the failure in evidence and knowledge, and produced a research report documenting the scientific limitation. This is exactly the expected behaviour.

---

## GO Promotion Path

When all 6 critical blockers are resolved, the following process should be followed to promote to Beta:

### Step 1 — Resolve Non-BUG-001 Blockers (Week 1)

```bash
# BUG-002: AppShell.tsx — Add SkipNav
# Already exists: components/a11y/SkipNav.tsx
# Add: <SkipNav href="#main-content" /> before <Sidebar> in AppShell.tsx

# BUG-003: Add useReducedMotion() to all Framer Motion components
# AppShell.tsx, Sidebar.tsx — wrap transitions with reduced-motion check

# BUG-004: CI — Add pip-audit
# .github/workflows/ci.yml — add pip-audit step to backend test job

# BUG-005: CI — Add pnpm audit
# .github/workflows/ci.yml — add pnpm audit --audit-level=high step

# BUG-006: Fix Python version target
# services/api/pyproject.toml — requires-python = ">=3.13"
# Update ruff.target-version, black.target-version, mypy.python_version
```

Estimated effort: **4–6 hours total**

### Step 2 — Wire Domain API Endpoints (Sprint M015)

Priority order for backend wiring:
1. `GET /api/v1/experiments` — experiment list and detail (filesystem-backed)
2. `GET /api/v1/evidence` — evidence list (filesystem-backed)
3. `GET /api/v1/research/hypotheses` — hypothesis CRUD
4. `GET /api/v1/research/experiment-configs` — config CRUD
5. `GET /api/v1/validations` — validation list
6. `GET /api/v1/knowledge` — knowledge node list
7. `GET /api/v1/reports` — report list
8. `GET /api/v1/datasets` — dataset list
9. Evidence Explorer and Knowledge Explorer endpoints (requires DuckDB layer)
10. Live execution streaming (requires SSE design — BUG-008)

### Step 3 — High-Priority Issue Sprint (alongside M015)

- BUG-007: Fix route ordering in experiments router
- BUG-009: Restrict CORS methods/headers
- BUG-010: Align coverage floor to 90% in release.yml
- BUG-012: Implement RouteAnnouncer in AppShell
- BUG-015: Fix Docker Compose port mapping

### Step 4 — Beta Promotion Verification

```bash
# 1. Verify all 6 critical blockers are resolved
# 2. Run full CI suite
pnpm test:ci
cd services/api && pytest --cov --cov-fail-under=90

# 3. Run pip-audit and pnpm audit (must pass with 0 high/critical CVEs)
cd services/api && pip-audit
cd quantlab && pnpm audit --audit-level=high

# 4. Run accessibility test suite
cd apps/studio && pnpm test -- src/test/accessibility.test.tsx

# 5. Verify SkipNav and RouteAnnouncer present in AppShell.tsx
# 6. Verify prefers-reduced-motion in AppShell and Sidebar
# 7. Verify Python 3.13 target in services/api/pyproject.toml
# 8. Execute end-to-end workflow via Studio API (not mock):
#    - Create hypothesis via POST /api/v1/research/hypotheses
#    - Configure experiment via POST /api/v1/research/experiment-configs
#    - Execute experiment
#    - Verify evidence via GET /api/v1/evidence
#    - Check validation via GET /api/v1/validations
#    - Verify knowledge via GET /api/v1/knowledge
#    - Generate report via GET /api/v1/reports
# 9. Cut Beta tag: git tag -a v0.9.0-beta -m "QuantLab v0.9 Beta"
# 10. Publish GitHub Release draft
```

---

## Research Quality Recommendation

Before external Beta research validation is meaningful:

1. **Acquire a proper research dataset.** The sample OHLCV dataset (~100 rows, 1 symbol) is insufficient for any research program beyond RP-001 mechanics validation. A dataset with ≥ 1,000 rows per symbol across ≥ 5 symbols is the minimum for scientifically relevant Beta research.

2. **Re-execute RP-002 through RP-011 with the real dataset** after backend endpoints are wired. The M014 Beta programs validated pipeline mechanics, not research conclusions.

3. **Add dataset minimum-row validation** to the experiment configuration step. Experiments requiring SMA-200, RSI-14, or MACD should fail fast at configuration time if the dataset has insufficient rows.

4. **Add walk-forward validation** (RP-012) as the first post-Beta research program. Out-of-sample validation is the single most important missing scientific feature.

---

## Risk Register — Post-Decision

### Accepted Risks (proceeding to M015 with NO GO decision acknowledged)

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| BUG-001 wiring takes longer than estimated (2–4 weeks) | Medium | High | Time-box to 4 weeks; prioritise read-only endpoints first |
| CVEs discovered in pip-audit/pnpm audit | Medium | High | Run audit now (before tag); patch before Beta |
| Additional accessibility issues found in A11Y audit | High | Medium | Schedule full axe-core audit alongside BUG-002/003 fix |
| Real backend performance exceeds budgets | Medium | Medium | Benchmark after wiring; apply DuckDB indexing if needed |
| Multi-timeframe momentum pipeline exceeds 5s with real data | High | Low | Optimise weekly resampling; async execution option |

### Risks That Would Escalate NO GO to HARD STOP

| Scenario | Action |
|----------|--------|
| CVE of CRITICAL severity found in pip-audit/pnpm audit | Do not cut any tag until patched |
| Legal/compliance objection to WCAG violations in externally-facing UI | Do not cut Beta tag until A11Y blockers resolved |
| Backend wiring reveals fundamental architectural incompatibility between FastAPI routers and domain packages | Architecture review required before M015 proceeds |

---

## Decision Authority Sign-Off

| Role | Verdict | Rationale | Date |
|------|---------|-----------|------|
| Release Manager | **NO GO** | Critical blockers unresolved; CI auditing absent | 2026-08-29 |
| Principal QA Engineer | **NO GO** | BUG-001 makes Studio validation impossible; 2 WCAG blockers open | 2026-08-29 |
| Staff Product Manager | **NO GO** | Mock-only UX cannot represent the product to external testers | 2026-08-29 |
| Principal Quant Research Director | **CONDITIONAL GO** | Python pipeline is validated; GO when API connected | 2026-08-29 |

**Final Decision: NO GO**  
**Required Approvals for GO Promotion: All 4 roles must sign off after critical blockers resolved.**

---

## Summary Statement

> QuantLab's research pipeline is proven. Its architecture is sound. Its design is production-quality. The platform is **85% ready for Beta** — meaning the depth of what is built is impressive, but the final 15% (backend wiring, 2 accessibility fixes, CI security auditing, Python version alignment) must be completed before the product can be presented to external users with integrity.
>
> The NO GO decision is not a setback. It is the Beta Validation Program working as designed: catching real issues before they reach users.  
>
> With 4–6 hours of immediate fixes and one focused sprint to wire domain endpoints, QuantLab will be ready for public Beta. The research foundation is ready. The platform just needs to be connected.

---

*Generated: 2026-08-29 | QuantLab M014 Internal Beta Validation Program | Release Manager*

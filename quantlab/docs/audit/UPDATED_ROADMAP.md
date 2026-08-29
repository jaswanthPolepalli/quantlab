# Updated Product Roadmap — QuantLab (Post-M013 Audit)

**Document:** ROADMAP-UPDATED-001  
**Milestone:** M013 – System Architecture & Release Readiness Audit  
**Based On:** `02_Product/Roadmap.md` (v0.1.0, 2026-08-27)  
**Auditor:** Principal Software Architect  
**Date:** 2026-08  

---

## Audit Findings on Current Roadmap

### 1. Roadmap Is Significantly Out of Date

The current `Roadmap.md` describes:
- Phase 0 (Foundation) as "In Progress"
- Phase 1 (Architecture) as "Not Started"
- Phase 2 (Core Infrastructure) as "Not Started"
- All subsequent phases as "Not Started"

**Actual State (M013 RC1):**
- Phase 0 (Foundation): ✅ **Complete**
- Phase 1 (Architecture): ✅ **Complete** (ADRs accepted, tech stack decided, standards approved)
- Phase 2 (Core Infrastructure): ✅ **Substantially Complete** (Python pipeline packages, FastAPI, Next.js Studio, Docker, CI/CD)
- Phase 3 (Research Platform): ✅ **Substantially Complete** (experiment tracking, evidence store, knowledge engine, research workspace, RP-001 study)
- Phase 4 (Production Hardening): 🔵 **In Progress** (this is where M013–M015 sits)

**Recommendation:** The Roadmap needs a complete rewrite to reflect actual state. The phase-based model no longer matches reality.

### 2. Remove Unnecessary Milestones

| Phase | Milestone | Recommendation | Reason |
|-------|-----------|----------------|--------|
| Phase 0 | M0.1 EPO Bootstrap | ✅ **Close as Done** | Complete |
| Phase 0 | M0.2 Governance Activation | ✅ **Close as Done** | Constitution, Decision Log, Risk Register exist |
| Phase 1 | M0.3 Architecture Definition | ✅ **Close as Done** | ADR_Index, Architecture_Index present |
| Phase 1 | M0.4 Engineering Standards | ✅ **Close as Done** | DoD, Coding Guidelines, Review Checklists all present |
| Phase 2 | M1.0 Market Data Ingestion | 🔄 **Reframe** | `data-loader` implements CSV ingestion; market data feed is a separate future item |
| Phase 2 | M1.1 Data Storage | 🔄 **Reframe** | Filesystem evidence store + DuckDB declared; PostgreSQL deferred |
| Phase 2 | M1.2 Application Framework | ✅ **Close as Done** | FastAPI + Next.js Studio fully bootstrapped |
| Phase 2 | M1.3 Internal Developer Environment | ✅ **Close as Done** | Docker, scripts, onboarding all complete |
| Phase 3 | M2.0 Backtesting Engine | 🔵 **Planned** | Not yet implemented |
| Phase 3 | M2.1 Signal Research Framework | 🔄 **Partially Done** | SMA feature in `quantlab_features`; full signal library is future work |
| Phase 3 | M2.2 Experiment Tracking | ✅ **Close as Done** | Full experiment lifecycle in `quantlab_experiments` |
| Phase 3 | M2.3 Research Analytics Dashboard | ✅ **Close as Done** | Studio Dashboard with all widgets complete |

### 3. Combine Similar Work

**Combine M1.0 + M1.1 → "Data Pipeline v2":** Both concern data ingestion and storage. The current filesystem-based approach is a working v1; a DuckDB-backed v2 with real market data feeds is the natural next step.

**Combine Observability items:** M3.0 (Observability Stack) from Phase 4 can be merged with the current auth/API work in M013 to form a single "Production Hardening" milestone.

### 4. Reorder Priorities (ROI Analysis)

| Rank | Item | ROI | Rationale |
|------|------|-----|-----------|
| 1 | **M013: Security Hardening** (auth, deps scanning, security headers) | 🔴 Critical | Zero auth = cannot deploy to any multi-user environment |
| 2 | **M013: Domain API Endpoints** (experiments, evidence, knowledge) | 🔴 Critical | BACKEND mode is currently non-functional; all research data is mock |
| 3 | **M013: Accessibility Pass** (skip link, reduced motion, lang, ARIA) | 🔴 Critical | 4 WCAG AA failures block Beta release |
| 4 | **M013: CI Quality Gates** (frontend coverage floor, audit steps) | 🟠 High | Coverage regressions and CVEs will go undetected |
| 5 | **M014: Backtesting Engine v1** | 🟠 High | Highest user-facing value; enables real strategy research |
| 6 | **M014: Python Package Matrix CI** | 🟠 High | Current shared-venv CI has poor failure isolation |
| 7 | **M014: OpenTelemetry Integration** | 🟡 Medium | Required for production observability |
| 8 | **M014: DuckDB Evidence Index** | 🟡 Medium | Required for > 500 evidence files |
| 9 | **M014: PostgreSQL + Alembic** | 🟡 Medium | Long-term persistence for multi-user Beta |
| 10 | **M015: Live Execution Streaming** (SSE/WebSocket) | 🟡 Medium | Required for research journey live execution UI |
| 11 | **M015: Signal Library Expansion** (RSI, MACD, Bollinger) | 🟡 Medium | Enables richer research programs |
| 12 | **M016: External integrations** (Databricks, Bloomberg) | 🔵 Later | High complexity, narrow Beta need |

---

## Recommended Updated Roadmap

### Phase 4 — Production Hardening (NOW — M013–M014)

**Exit Criteria for Beta:**
- [ ] Authentication in place (API key minimum, OAuth2 preferred)
- [ ] All WCAG AA blockers resolved
- [ ] Domain API endpoints implemented (experiments, evidence, knowledge)
- [ ] Dependency vulnerability scanning in CI
- [ ] Frontend coverage floor enforced

**Milestones:**

#### M013 — Beta Release Readiness (Current)
- Security hardening (auth, headers, CORS, dep scanning)
- Accessibility pass (skip nav, reduced motion, ARIA, lang)
- CI quality gates (coverage floors, audit steps)
- Backend API stubs (501 for all planned endpoints)
- Resolve critical/high technical debt items

**Target: Beta release gate**

#### M014 — Domain API Implementation
- Implement FastAPI routers for experiments, evidence, knowledge, validation
- Connect Python domain packages to API endpoints
- DuckDB-backed evidence aggregation for list/search/stats endpoints
- Switch Studio to AUTO mode (real backend with MOCK fallback)
- Python package matrix CI (parallel, isolated per-package)
- Coverage upload to Codecov

#### M015 — Research Platform Maturity
- Backtesting engine v1 (vectorized, filesystem-based)
- Signal library expansion (RSI, MACD, Bollinger Bands)
- Live execution streaming (Server-Sent Events)
- OpenTelemetry integration (traces on domain operations)
- SLO definition and basic alerting

### Phase 5 — Scale & Ecosystem (NEXT — M016+)

#### M016 — Persistence & Multi-User
- PostgreSQL + Alembic migrations
- Multi-user authentication (OAuth2 / JWT)
- Role-based access control (researcher, reviewer, admin)
- Session management and audit log

#### M017 — Advanced Analytics
- Multi-factor performance attribution
- Cross-program knowledge synthesis
- Automated contradiction detection
- Research quality scoring

#### M018 — External Integrations (LATER)
- Market data feed integrations (Polygon, Alpaca, Interactive Brokers)
- Databricks/Spark for large-scale backtests
- External API distribution (select consumers)

---

## Milestones to Remove or Merge

| Action | Milestone | Reason |
|--------|-----------|--------|
| ✅ Close | M0.1, M0.2 | Complete |
| ✅ Close | M0.3, M0.4 | Complete |
| ✅ Close | M1.2, M1.3 | Complete |
| ✅ Close | M2.2, M2.3 | Complete |
| 🔄 Reframe | M1.0, M1.1 | Merge into "Data Pipeline v2" as M015 sub-item |
| 🔄 Reframe | M2.1 | Partial — include signal expansion in M015 |
| 🔄 Merge | M3.0, M3.1, M3.2 | Merge into M015 as "Observability & SLOs" |
| 🔄 Rename | M3.3 | Rename to "M016: Release Pipeline Automation" |

---

## Highest ROI Summary

> **For maximum Beta readiness impact in the shortest time:**

1. **Fix the 3 critical security items** (auth, dep scanning, security headers) — ~1 day effort, unblocks Beta deployment
2. **Fix the 4 critical accessibility items** (skip nav, reduced motion, lang, ARIA) — ~4 hours, unblocks WCAG AA compliance
3. **Add coverage floors and CI audit steps** — ~2 hours, prevents future regressions
4. **Implement domain API stubs (501)** — ~4 hours, makes BACKEND mode viable for demo

These 4 actions represent approximately **2 days of engineering effort** and clear the Beta release gate.

**Full domain API implementation** (experiments, evidence, knowledge endpoints) is the highest-value subsequent milestone, enabling real research data to flow through the Studio.

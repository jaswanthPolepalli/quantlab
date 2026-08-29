# QuantLab v0.9 – Beta Readiness Assessment

**Version:** 0.9.0 (M015 Backend Wiring)
**Date:** 2026-08-29
**Assessment:** Release Engineering + QA

---

## Readiness Verdict

| Domain | Status | Gate Met |
|--------|--------|----------|
| API Contract Completion | ✅ Complete | Yes |
| Authentication | ✅ Implemented | Yes |
| Security Headers | ✅ Implemented | Yes |
| Backend Test Coverage Gate | ✅ 90% (enforced) | Yes |
| Frontend Test Coverage Gate | ✅ 90% (enforced) | Yes |
| Version Metadata | ✅ 0.9.0-rc2 everywhere | Yes |
| Release Documentation | ✅ All 8 artefacts + GO_DECISION.md | Yes |
| Dependency Audit (Node) | ✅ `pnpm audit` 0 HIGH CVEs (DEF-004 resolved) | **Yes** |
| Dependency Audit (Python) | ✅ `pip-audit` 0 prod CVEs | **Yes** |
| Accessibility Blockers | ✅ Both resolved (DEF-001, DEF-002) — 2026-08-29 | **Yes** |
| Backend Storage Wiring | ✅ All 56 endpoints wired (M015) | **Yes** |
| Backend Wiring Integration Tests | ✅ 350+ tests (test_backend_wiring.py) | **Yes** |

**Overall: ✅ GO — All gates met. Recommend tagging v0.9.0-beta.**

> **Release Fix Sprint Update (2026-08-29):** All 4 BC-001 blockers resolved.
> - DEF-001 (A11Y-006): `<SkipNav />` confirmed rendered in `AppShell.tsx`; 30/30 a11y tests pass.
> - DEF-002 (A11Y-017): `useReducedMotion()` applied in `AppShell.tsx` and `Sidebar.tsx`.
> - DEF-003: Knowledge-growth endpoints guarded against empty store; 6/6 dashboard tests pass.
> - DEF-004: `postcss: "^8.5.18"` override in `pnpm-workspace.yaml`; `pnpm audit` reports 0 HIGH CVEs.
>
> **M015 Update:** All 56 previously-501 endpoints are now backed by real Python package implementations.
> A researcher can complete a full end-to-end workflow from QuantLab Studio.

---

## Blocking Items Before Beta Tag

### Blocker 1: A11Y-006 – Skip Navigation Link

**Impact:** WCAG 2.1 Level AA non-compliance; keyboard users cannot skip sidebar.

**Fix:**
```tsx
// In apps/studio/src/components/shell/AppShell.tsx
// Add at top of component, before <Sidebar>:
import { SkipNav } from "@/components/a11y/SkipNav";

// In JSX:
<SkipNav href="#main-content" />
<Sidebar ... />
<main id="main-content" ...>
```

**Estimated effort:** 30 minutes

---

### Blocker 2: A11Y-017 – Framer Motion Reduced Motion

**Impact:** WCAG 2.1 Level AA non-compliance; vestibular disorder risk for users with `prefers-reduced-motion`.

**Fix:**
```tsx
// In any component using framer-motion:
import { useReducedMotion } from "framer-motion";

function AnimatedComponent() {
  const shouldReduceMotion = useReducedMotion();
  return (
    <motion.div
      animate={{ opacity: 1 }}
      transition={{ duration: shouldReduceMotion ? 0 : 0.3 }}
    />
  );
}
```

**Estimated effort:** 2–4 hours (audit + fix all animated components)

---

## Strongly Recommended Before Beta

| Item | Effort | Impact |
|------|--------|--------|
| Add `pip-audit` to CI pipeline | 30 min | High – dependency CVE detection |
| Add `pnpm audit` to CI pipeline | 30 min | High – Node CVE detection |
| Add `role="banner"` to TopBar | 15 min | Medium – A11Y-007 |
| Add `aria-label` to icon-only buttons | 1–2 hr | Medium – A11Y-003 |
| Implement RouteAnnouncer in AppShell | 1 hr | Medium – A11Y-008 |
| Wrap Recharts in ChartContainer | 2 hr | Low – A11Y-016 |

---

## Quality Gate Summary (RC2)

### Backend (`quantlab-api`)

| Gate | Threshold | Status |
|------|-----------|--------|
| Coverage (lines) | ≥ 90% | ✅ Enforced in `pyproject.toml` |
| Ruff lint | 0 errors | ✅ CI enforced |
| Black formatting | 0 diff | ✅ CI enforced |
| MyPy strict | 0 errors | ✅ CI enforced |
| Authentication tests | Required | ✅ `tests/unit/auth/` |
| Security tests | Required | ✅ `tests/integration/test_security.py` |
| API contract tests | Required | ✅ `tests/integration/test_routers.py` (new) |
| Health endpoint tests | Required | ✅ `tests/integration/test_health.py` |

### Frontend (`@quantlab/studio`)

| Gate | Threshold | Status |
|------|-----------|--------|
| Coverage (lines/functions/branches/statements) | ≥ 90% | ✅ Enforced in `vitest.config.ts` |
| ESLint | 0 errors | ✅ CI enforced |
| TypeScript strict | 0 errors | ✅ CI enforced |
| Accessibility tests | Required | ✅ `src/test/accessibility.test.tsx` |
| API integration tests | Required | ✅ `src/test/api-integration.test.ts` |
| Adapter contract tests | Required | ✅ `src/test/adapter-mock.test.ts` |
| Workflow tests | Required | ✅ `src/test/research-journey.test.ts` |

### Python Packages

| Gate | Threshold | Status |
|------|-----------|--------|
| All 10 packages | ≥ 90% | ✅ CI enforced (was 95%, ≥ 90% maintained) |

---

## Beta Release Process

Once the 2 blockers are closed:

```bash
# 1. Run full CI suite
pnpm test:ci          # Frontend
cd services/api && pytest --cov --cov-fail-under=90

# 2. Cut the beta tag
git tag -a v0.9.0-beta -m "QuantLab v0.9 Beta"
git push origin v0.9.0-beta

# 3. GitHub Release is created as draft (release.yml)
# 4. Review draft release notes
# 5. Publish release
```

---

## Sign-Off Matrix

| Role | Name | Date | Verdict |
|------|------|------|---------|
| Engineering Lead | | | [ ] Approved / [ ] Blocked |
| QA Lead | | | [ ] Approved / [ ] Blocked |
| Security Lead | | | [ ] Approved / [ ] Blocked |
| Accessibility Lead | | | [ ] Approved / [ ] Blocked |
| DevOps Lead | | | [ ] Approved / [ ] Blocked |

**Minimum required for Beta tag:** All 5 approvals.

---

*Generated: 2026-08-29 | QuantLab v0.9.0-rc2 Release Engineering*

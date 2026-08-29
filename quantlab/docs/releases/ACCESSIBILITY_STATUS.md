# QuantLab v0.9 RC2 – Accessibility Status

**Version:** 0.9.0-rc2  
**Date:** 2026-08-29  
**Standard:** WCAG 2.1 Level AA

---

## RC2 Accessibility Posture

### ✅ Passing

| ID | Check | Status | Notes |
|----|-------|--------|-------|
| A11Y-001 | `lang="en"` on `<html>` | ✅ Pass | Verified in `app/layout.tsx` |
| A11Y-002 | Sidebar `<nav>` has `aria-label` | ✅ Pass | `aria-label="Main navigation"` present |
| A11Y-004 | Focus visible on interactive elements | ✅ Pass | Tailwind `focus-visible:ring` classes applied |
| A11Y-005 | Colour contrast for primary text | ✅ Pass | Design tokens verified ≥ 4.5:1 |
| A11Y-009 | Keyboard navigation: Tab order logical | ✅ Pass | No tabindex manipulation |
| A11Y-010 | Radix UI components keyboard accessible | ✅ Pass | Radix primitives are ARIA-compliant |
| A11Y-011 | Dialog/modal focus trap | ✅ Pass | Radix `@radix-ui/react-dialog` handles focus trap |
| A11Y-012 | Screen reader test: Sidebar labels | ✅ Pass | All nav items have text or `aria-label` |
| A11Y-013 | Page `<title>` set per route | ✅ Pass | Next.js metadata API used in all page files |
| A11Y-014 | Error states announced | ✅ Pass | `ApiErrorBoundary` uses `role="alert"` |
| A11Y-015 | Form labels associated with inputs | ✅ Pass | `@radix-ui/react-label` + `htmlFor` |

### ⚠️ Open – Blocking Beta Promotion

| ID | Severity | Finding | Resolution Path |
|----|----------|---------|----------------|
| A11Y-006 | 🔴 BLOCKER | Skip navigation link absent in `AppShell.tsx` | Add `<SkipNav>` component (exists in `components/a11y/SkipNav.tsx`) to `AppShell.tsx` before the sidebar renders. Target: `#main-content`. |
| A11Y-017 | 🔴 BLOCKER | Framer Motion animations ignore `prefers-reduced-motion` | Wrap all `framer-motion` `motion.*` components with `useReducedMotion()` hook or configure `AnimatePresence` with `mode="wait"` and zero duration when reduced motion is preferred. |

### ⚠️ Open – Recommended Before Beta

| ID | Severity | Finding | Resolution Path |
|----|----------|---------|----------------|
| A11Y-003 | MEDIUM | Icon-only buttons missing `aria-label` in some shell components | Audit `TopBar.tsx`, `NotificationsPanel.tsx`, `CommandPalette.tsx` for icon buttons without visible text. Add `aria-label` or `aria-labelledby`. |
| A11Y-007 | MEDIUM | `role="banner"` missing on `TopBar` | Add `role="banner"` to the outermost element of `TopBar.tsx`. |
| A11Y-008 | MEDIUM | Focus not managed after route changes | Implement `RouteAnnouncer` (exists in `components/a11y/RouteAnnouncer.tsx`) in `AppShell.tsx`. |
| A11Y-016 | LOW | Chart components lack `role="img"` and `aria-label` | `ChartContainer` wrapper exists in `components/a11y/ChartContainer.tsx`. Wrap all Recharts instances. |
| A11Y-018 | LOW | `text-tertiary` contrast not formally verified | Run automated axe-core contrast audit on all grey text tokens. |

---

## Automated Accessibility Testing

The Studio test suite includes `src/test/accessibility.test.tsx` with `jest-axe`
integration. It currently covers:

- AppShell structure
- SkipNav presence (will fail until A11Y-006 is fixed)
- RouteAnnouncer (will fail until A11Y-008 is fixed)

Run accessibility tests:

```bash
cd quantlab/apps/studio
pnpm test -- --reporter=verbose src/test/accessibility.test.tsx
```

---

## Pre-Beta Accessibility Checklist

```
[ ] A11Y-006 – Add SkipNav to AppShell.tsx
[ ] A11Y-017 – Add prefers-reduced-motion support to Framer Motion
[ ] A11Y-003 – Audit icon-only buttons for aria-label
[ ] A11Y-007 – Add role="banner" to TopBar
[ ] A11Y-008 – Implement RouteAnnouncer
[ ] Run axe-core audit on all primary routes
[ ] Manual keyboard navigation smoke test
```

---

*Last updated: 2026-08-29 | QuantLab v0.9.0-rc2*

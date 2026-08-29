# Accessibility Review — QuantLab RC1 → Beta

**Document:** A11Y-AUDIT-001  
**Milestone:** M013 – System Architecture & Release Readiness Audit  
**Auditor:** Accessibility Lead  
**Standard:** WCAG 2.1 Level AA  
**Date:** 2026-08  
**Status:** Final  

---

## 1. Executive Summary

QuantLab Studio uses Radix UI primitives, which provide strong ARIA and keyboard navigation foundations for interactive components (dialogs, dropdowns, popovers, select, tabs, tooltips). The design system has solid contrast token definitions. However, several structural accessibility gaps exist that must be resolved before Beta, particularly around focus management, skip navigation, screen reader landmark regions, and reduced motion support.

---

## 2. WCAG AA Compliance Audit

### 2.1 Perceivable

#### Colour Contrast (1.4.3 — AA requires 4.5:1 for text, 3:1 for large text)

The design system defines OKLCH-based semantic tokens. Estimated contrast ratios:

| Token Pair | Use | Dark Mode Ratio | Light Mode Ratio | WCAG AA |
|-----------|-----|----------------|-----------------|---------|
| `text-primary` on `surface-0` | Body text | ~15:1 | ~17:1 | ✅ Pass |
| `text-secondary` on `surface-0` | Metadata | ~6:1 | ~6:1 | ✅ Pass |
| `text-tertiary` on `surface-0` | Hints | ~3.2:1 | ~3.8:1 | ⚠️ Borderline (fails for small text) |
| `text-disabled` on `surface-0` | Disabled state | ~1.8:1 | ~2.2:1 | ❌ Intentional (disabled) |
| `brand-400` on `surface-0` | Focus ring, accent | ~3.5:1 | ~4.0:1 | ⚠️ Borderline for icon-only uses |
| `success` on `surface-0` | Status indicators | ~5:1 | ~4.6:1 | ✅ Pass |
| `error` on `surface-0` | Error states | ~4.5:1 | ~4.2:1 | ⚠️ Borderline |

**Finding [A11Y-001] ⚠️ MEDIUM:** `text-tertiary` (hints, placeholder labels) may fall below 4.5:1 for small text in both dark and light modes. A contrast audit tool (e.g., `axe-core`) should be run against rendered pages.

**Finding [A11Y-002] ⚠️ MEDIUM:** `brand-400` used as the focus ring colour (`outline: 2px solid var(--color-brand-400)`) achieves approximately 3.5:1 against `surface-0`. WCAG 2.2 Focus Appearance (1.4.11) requires minimum 3:1 for UI component boundaries, so this passes, but increasing to `brand-300` would provide more margin.

#### Text Alternatives (1.1.1)

**Finding [A11Y-003] ⚠️ HIGH:** Phosphor Icons are used extensively throughout the UI. Icon-only buttons and interactive elements must have accessible labels. Radix UI's `Tooltip` component wraps icons in the Sidebar and TopBar, but it is unclear if all icon-only actions have `aria-label` attributes.

**Recommendation:** Audit all `<button>` elements containing only icons. Ensure each has either `aria-label="..."` or a visually hidden `<span>` with the action description.

#### Information Not Conveyed by Colour Alone (1.4.1)

**Finding [A11Y-004] ⚠️ MEDIUM:** Status badges (e.g., experiment status: Running, Completed, Failed) use colour-coded `Badge` variants. These must also include a text label. From the component structure, `Badge` components appear to render text alongside colour — this should be verified in rendered output.

### 2.2 Operable

#### Keyboard Navigation (2.1.1)

**Finding [A11Y-005] ✅ PASS:** Radix UI primitives used in the Studio (`DropdownMenu`, `Dialog`, `Select`, `Tabs`, `Popover`, `Tooltip`) implement full keyboard navigation (arrow keys, Enter, Escape, Tab/Shift+Tab) per their respective ARIA patterns.

**Finding [A11Y-006] 🔴 CRITICAL:** There is **no skip navigation link** in `AppShell.tsx` or `layout.tsx`. Users navigating by keyboard must tab through the entire Sidebar (multiple navigation links) to reach the main content area on every page load.

```tsx
// Missing in AppShell.tsx:
<a href="#main-content" className="sr-only focus:not-sr-only">
  Skip to main content
</a>
```

Note: `<main id="main-content" tabIndex={-1}>` IS present in `AppShell.tsx`, which is the correct target — only the skip link itself is missing.

**Finding [A11Y-007] ⚠️ HIGH:** The `CommandPalette` component (`cmdk`) opens with `Ctrl+K`. Users who navigate by keyboard need to be able to find and activate this from documentation, as there is no visible trigger. Ensure a visible "Open Command Palette" button exists in the `TopBar` with `aria-keyshortcuts="Control+k"`.

#### Focus Management (2.4.3)

**Finding [A11Y-008] ⚠️ HIGH:** Page transitions use Framer Motion (`opacity: 0 → 1, y: 6 → 0` in `AppShell`). After client-side navigation, focus is not explicitly moved to the main content area. Screen reader users may not be announced that the page has changed.

**Recommendation:** After route changes, programmatically focus `#main-content` (which already has `tabIndex={-1}`):
```tsx
// In a route-change listener:
document.getElementById("main-content")?.focus();
```

**Finding [A11Y-009] ⚠️ MEDIUM:** `NotificationsPanel` and `CommandPalette` are overlay panels. Focus should be trapped within these panels when open and returned to the trigger element when closed. Radix UI `Dialog` handles this; verify that `cmdk` (CommandPalette) also traps focus correctly.

#### Focus Visible (2.4.7 / 2.4.11)

**Finding [A11Y-010] ✅ PASS:** `globals.css` defines a global `:focus-visible` style:
```css
:focus-visible {
  outline: 2px solid var(--color-brand-400);
  outline-offset: 2px;
  border-radius: var(--radius-sm);
}
```
This is applied universally and uses `:focus-visible` (not `:focus`) correctly. ✅

**Finding [A11Y-011] ⚠️ LOW:** Some interactive elements may override `outline: none` via Tailwind's `focus:outline-none` class. Audit for any component that suppresses the focus ring without providing an alternative.

#### Timing (2.2.1)

**Finding [A11Y-012] ✅ PASS:** No auto-advancing carousels, session timeouts, or time-limited interactions are present in the current UI.

### 2.3 Understandable

#### Language of Page (3.1.1)

**Finding [A11Y-013] ✅ PASS (VERIFIED):** `lang="en"` IS present in `apps/studio/src/app/layout.tsx`:
```tsx
<html lang="en" suppressHydrationWarning>
```
This was confirmed by reading the file directly. Remove from blocking checklist.

#### Labels for Inputs (3.3.2)

**Finding [A11Y-014] ⚠️ MEDIUM:** Filter bars (`FilterBar.tsx` in evidence), search inputs, and form controls throughout the Studio must have associated `<label>` elements or `aria-label` attributes. These should be audited — the current implementation is not visible in the reviewed code.

### 2.4 Robust

#### ARIA Usage (4.1.2)

**Finding [A11Y-015] ✅ PASS:** Radix UI primitives correctly implement ARIA roles, states, and properties per the ARIA Authoring Practices Guide. No custom ARIA is being written in the reviewed components.

**Finding [A11Y-016] ⚠️ MEDIUM:** Dashboard chart components (`EvidenceSummaryChart`, `KnowledgeGrowthChart`, etc.) are Recharts SVG elements. SVG charts are not inherently accessible to screen readers.

**Recommendation:** Add `role="img"` and `aria-label="[Chart description]"` to each chart container. Provide a data table alternative (visually hidden or collapsible) for screen reader users.

---

## 3. Reduced Motion Support

**Finding [A11Y-017] 🔴 CRITICAL:** Framer Motion animations in `AppShell.tsx` (page transitions) and `Sidebar.tsx` are applied without checking `prefers-reduced-motion`.

```tsx
// Current — no motion preference check:
<motion.div
  initial={{ opacity: 0, y: 6 }}
  animate={{ opacity: 1, y: 0 }}
  transition={{ duration: 0.22 }}
>
```

Users with vestibular disorders who set `prefers-reduced-motion: reduce` in their OS will still see animations.

**Recommendation:** Use Framer Motion's `useReducedMotion()` hook:
```tsx
import { useReducedMotion } from "framer-motion";

function AppShell({ children }) {
  const shouldReduceMotion = useReducedMotion();
  // ...
  <motion.div
    initial={{ opacity: 0, y: shouldReduceMotion ? 0 : 6 }}
    animate={{ opacity: 1, y: 0 }}
    transition={{ duration: shouldReduceMotion ? 0 : 0.22 }}
  >
```

Alternatively, add a CSS media query to `globals.css`:
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
```

---

## 4. Screen Reader Compatibility

**Finding [A11Y-018] ⚠️ MEDIUM (PARTIALLY VERIFIED):** The Studio's `<main id="main-content">` is present. `Sidebar.tsx` already sets `aria-label="Main navigation"` on the `<nav>` element. ✅ The `TopBar` component is missing `role="banner"` or a `<header>` wrapper for screen reader landmark navigation.

Required remaining addition:
```html
<header role="banner">  <!-- TopBar — add to TopBar.tsx wrapper -->
```

`<nav aria-label="Main navigation">` — ✅ Already present in Sidebar.tsx  
`<main id="main-content">` — ✅ Already present in AppShell.tsx

**Finding [A11Y-019] ⚠️ MEDIUM:** Dynamic content updates (e.g., new notifications appearing, filter results updating) are not announced to screen readers via `aria-live` regions. The `NotificationsPanel` should include:
```html
<div aria-live="polite" aria-relevant="additions">
  <!-- notification items -->
</div>
```

---

## 5. Accessibility Summary

| ID | Criterion | Severity | Status |
|----|-----------|----------|--------|
| A11Y-001 | Colour contrast (text-tertiary) | MEDIUM | ⚠️ Needs audit |
| A11Y-002 | Focus ring contrast | MEDIUM | ⚠️ Borderline |
| A11Y-003 | Icon-only button labels | HIGH | ⚠️ Must audit |
| A11Y-004 | Status colour + text | MEDIUM | ⚠️ Verify |
| A11Y-005 | Radix UI keyboard nav | — | ✅ Pass |
| A11Y-006 | Skip navigation link | 🔴 CRITICAL | Missing |
| A11Y-007 | Command palette discoverability | HIGH | ⚠️ Add visible trigger |
| A11Y-008 | Focus on route change | HIGH | ⚠️ Add focus management |
| A11Y-009 | Focus trap in overlays | MEDIUM | ⚠️ Verify cmdk |
| A11Y-010 | Focus visible styles | — | ✅ Pass |
| A11Y-011 | focus:outline-none usage | LOW | ⚠️ Audit |
| A11Y-012 | No time limits | — | ✅ Pass |
| A11Y-013 | `lang` attribute — verified present | — | ✅ Pass |
| A11Y-014 | Form control labels | MEDIUM | ⚠️ Audit |
| A11Y-015 | Radix UI ARIA | — | ✅ Pass |
| A11Y-016 | Chart accessibility | MEDIUM | Add role + label |
| A11Y-017 | Reduced motion support | 🔴 CRITICAL | Not implemented |
| A11Y-018 | ARIA landmark regions (`nav` present, `header` missing on TopBar) | MEDIUM | Partial — add `role="banner"` to TopBar |
| A11Y-019 | Live region for notifications | MEDIUM | Missing |

### Pre-Beta Accessibility Gate (Required)

- [ ] A11Y-006: Add skip navigation link to `AppShell.tsx`
- [ ] A11Y-017: Implement `prefers-reduced-motion` support for all Framer Motion animations
- [ ] A11Y-018: Add `role="banner"` (or `<header>`) to TopBar (`aria-label` on nav already present in Sidebar)
- ~~A11Y-013: `lang="en"` — already present in `layout.tsx`~~ ✅ Not required
- [ ] A11Y-008: Manage focus after route changes
- [ ] A11Y-003: Audit icon-only buttons for `aria-label`

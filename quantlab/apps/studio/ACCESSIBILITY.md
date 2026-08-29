# Accessibility — QuantLab Studio

**Standard:** WCAG 2.2 Level AA  
**Last updated:** 2026-08  
**Owner:** Frontend / Platform Team  
**Audit baseline:** A11Y-AUDIT-001 (M013)

---

## Table of Contents

1. [Supported Assistive Technologies](#1-supported-assistive-technologies)
2. [Keyboard Shortcuts](#2-keyboard-shortcuts)
3. [Keyboard Navigation Reference](#3-keyboard-navigation-reference)
4. [Reduced Motion](#4-reduced-motion)
5. [Color Contrast](#5-color-contrast)
6. [ARIA Landmark Structure](#6-aria-landmark-structure)
7. [Focus Management](#7-focus-management)
8. [Screen Reader Support](#8-screen-reader-support)
9. [Charts & Graphs Accessibility](#9-charts--graphs-accessibility)
10. [Testing Process](#10-testing-process)
11. [Manual Keyboard Navigation Checklist](#11-manual-keyboard-navigation-checklist)
12. [Known Limitations](#12-known-limitations)
13. [Change Log](#13-change-log)

---

## 1. Supported Assistive Technologies

The following combinations have been tested or are actively supported:

| Assistive Technology | Browser | Platform | Support Level |
|---------------------|---------|----------|--------------|
| NVDA 2024+ | Firefox 120+ | Windows | Supported |
| NVDA 2024+ | Chrome 120+ | Windows | Supported |
| JAWS 2024+ | Chrome 120+ | Windows | Supported |
| VoiceOver | Safari 17+ | macOS | Supported |
| VoiceOver | Safari (iOS 17+) | iOS | Partial |
| TalkBack | Chrome | Android | Partial |
| Narrator | Edge | Windows | Partial |

**Note:** "Supported" means full functional testing has been completed. "Partial" means basic navigation works but some complex interactions may have gaps.

---

## 2. Keyboard Shortcuts

Global shortcuts available from any page:

| Shortcut | Action |
|----------|--------|
| `Tab` | Move focus forward |
| `Shift + Tab` | Move focus backward |
| `Enter` or `Space` | Activate focused element |
| `Escape` | Close active dialog / panel / palette |
| `⌘K` / `Ctrl+K` | Open Command Palette |
| `/` | Focus Evidence search input (on Evidence page) |
| `↑ / ↓` | Navigate Command Palette results |
| `↑ / ↓` | Navigate table rows (when row focused) |
| `Enter` | Open focused table row / execute selected command |

Sidebar & Navigation:

| Shortcut | Action |
|----------|--------|
| `Tab` into sidebar | Cycle through nav items |
| `Enter` on nav item | Navigate to section |
| `Space` on sidebar toggle | Expand / Collapse sidebar |

Research Journey:

| Shortcut | Action |
|----------|--------|
| `Escape` | Close Research Journey panel |
| `Tab` through stepper | Navigate between journey steps |
| `Enter` on step | Jump to that step (if unlocked) |

---

## 3. Keyboard Navigation Reference

### Sidebar
- All navigation links are focusable via `Tab`.
- Active page is indicated with `aria-current="page"`.
- Collapse toggle button has `aria-expanded` and `aria-label` ("Expand sidebar" / "Collapse sidebar").

### TopBar
- The header uses `role="banner"` for landmark navigation.
- Command palette trigger has `aria-keyshortcuts="Meta+k"`.
- Theme switcher uses `role="menu"` / `role="menuitemradio"`.
- User menu uses `role="menu"` / `role="menuitem"`.
- All icon-only buttons have explicit `aria-label`.
- Menus close on `Escape` and return focus to the trigger.

### Command Palette
- Dialog uses `role="dialog"` with `aria-modal="true"`.
- Input uses `role="combobox"` with `aria-expanded`, `aria-autocomplete="list"`, `aria-controls`.
- Results list uses `role="listbox"` with `role="option"` items.
- Active item tracked via `aria-activedescendant`.
- Arrow keys navigate results; `Enter` executes; `Escape` closes and returns focus.

### Evidence Explorer
- Filter search input has `aria-label="Search evidence"`.
- Filter type pills use `aria-pressed` (toggle buttons).
- Advanced filter panel uses `aria-expanded` / `aria-controls`.
- Table headers that sort have `aria-sort` (`"ascending"` / `"descending"`).
- Table rows are focusable (`tabIndex={0}`) and respond to `Enter` / `Space`.
- Sort column headers respond to `Enter` / `Space` to activate.

### Knowledge Graph
- SVG graph container has `role="img"` with `aria-label="Knowledge graph"`.
- Each node is a `role="button"` element with `tabIndex={0}` and `aria-pressed` for selection.
- Node `aria-label` includes type, name, and confidence percentage.
- Zoom/Pan controls have a `role="toolbar"` wrapper with individual `aria-label` on each button.
- Selected node info panel uses `role="status"` / `aria-live="polite"`.
- `Enter` / `Space` on a node selects / deselects it.

### Notifications Panel
- Opens as a `role="dialog"` with `aria-modal="true"`.
- Closes on `Escape`; focus returns to the notifications button.
- Mark-as-read button has `aria-label` specifying the notification title.
- Contains an `aria-live="polite"` region for real-time unread count.

### Research Journey
- Stepper uses `<nav aria-label="Research journey steps">`.
- Active step has `aria-current="step"`.
- Locked steps are `disabled` with `cursor-not-allowed`.
- Step transitions respond to `prefers-reduced-motion`.
- Close button has `aria-label="Close research journey (Escape)"`.

---

## 4. Reduced Motion

QuantLab Studio fully respects `prefers-reduced-motion`.

### Implementation
All Framer Motion components use `useReducedMotion()`:

```tsx
import { useReducedMotion } from "framer-motion";

const shouldReduceMotion = useReducedMotion();

<motion.div
  initial={{ opacity: 0, y: shouldReduceMotion ? 0 : 6 }}
  animate={{ opacity: 1, y: 0 }}
  transition={{ duration: shouldReduceMotion ? 0 : 0.22 }}
/>
```

### CSS Fallback
`globals.css` includes a blanket CSS fallback for any third-party or non-Motion animations:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

### What Changes with Reduced Motion
| Animation | Normal | Reduced Motion |
|-----------|--------|----------------|
| Page transitions | `opacity 0→1, y 6→0` | Instant (no motion) |
| Sidebar width | Animated expand/collapse | Instant |
| Sidebar label slide | `opacity + x` fade in | Instant |
| Nav active pill | `layoutId` spring | Instant |
| Command palette entry | `scale + y` fade | Instant |
| Notifications panel | `x + scale` slide | Instant |
| Research stepper pulse | Repeating ring animation | Removed entirely |
| Step hover/tap scale | `whileHover/whileTap` | Disabled |
| Connector line fill | `scaleX` 0→1 | Instant |
| Progress bar fill | `width` animated | Instant |
| ProgressTimeline entries | Staggered `x` slide-in | Instant, no stagger |
| ProgressTimeline active pulse | Repeating `scale+opacity` | Removed |
| "In progress" text pulse | `opacity` blink | Static text |
| KnowledgeGraph tooltips | `scale + opacity` | Instant |

---

## 5. Color Contrast

Design tokens targeting WCAG AA (4.5:1 for text, 3:1 for UI components):

| Token Pair | Usage | Dark Mode | Light Mode | WCAG AA |
|-----------|-------|-----------|------------|---------|
| `text-primary` on `surface-0` | Body text | ~15:1 | ~17:1 | ✅ |
| `text-secondary` on `surface-0` | Metadata | ~6:1 | ~6:1 | ✅ |
| `text-tertiary` on `surface-0` | Hints, labels | ~4.6:1 | ~4.8:1 | ✅ |
| `text-disabled` on `surface-0` | Disabled state | ~1.8:1 | ~2.2:1 | ⚠️ Intentional (disabled) |
| `brand-400` focus ring on `surface-0` | Focus indicator | ~3.5:1 | ~4.0:1 | ✅ (SC 1.4.11) |
| `success` on `surface-0` | Status indicators | ~5:1 | ~4.6:1 | ✅ |
| `error` on `surface-0` | Error states | ~4.5:1 | ~4.2:1 | ✅ |
| `brand-300` on `surface-1` | Active nav items | ~5.5:1 | ~5:1 | ✅ |

**Note:** Disabled element contrast intentionally falls below 4.5:1. WCAG 2.2 SC 1.4.3 explicitly exempts disabled UI components from contrast requirements.

### Focus Ring
```css
:focus-visible {
  outline: 2px solid var(--color-brand-400);
  outline-offset: 2px;
  border-radius: var(--radius-sm);
}
```
Uses `:focus-visible` (not `:focus`) to avoid showing outline for mouse clicks.

---

## 6. ARIA Landmark Structure

Every page follows this landmark hierarchy:

```
<html lang="en">
  <body>
    <!-- Skip navigation (visually hidden until focused) -->
    <a href="#main-content" class="sr-only focus:not-sr-only">
      Skip to main content
    </a>

    <!-- Route change announcer (sr-only live region) -->
    <div role="status" aria-live="polite" aria-atomic="true" class="sr-only" />

    <div> <!-- App shell root -->
      <aside aria-label="Primary sidebar">
        <nav aria-label="Main navigation">…</nav>
      </aside>

      <div> <!-- Content column -->
        <header role="banner">…</header>  <!-- TopBar -->

        <main id="main-content" tabIndex={-1}>
          <!-- Page content -->
        </main>
      </div>

      <!-- Overlays (rendered in portal order) -->
      <div role="dialog" aria-modal="true" aria-label="…">  <!-- CommandPalette -->
      <div role="dialog" aria-modal="true" aria-label="Notifications – N unread">  <!-- NotificationsPanel -->
    </div>
  </body>
</html>
```

---

## 7. Focus Management

### Skip Navigation
- A "Skip to main content" link is the first focusable element in the DOM.
- Only visible when focused (CSS `sr-only` + `focus:not-sr-only`).
- Target: `<main id="main-content" tabIndex={-1}>`.
- Implemented in: `src/components/a11y/SkipNav.tsx`

### Route Change Focus
- After every client-side navigation, `RouteAnnouncer` moves focus to `#main-content` programmatically.
- A polite live region announces: `"Navigated to [Page Title]"`.
- Implemented in: `src/components/a11y/RouteAnnouncer.tsx`

### Dialog / Panel Focus Return
- **CommandPalette:** Saves the trigger element ref on open; restores focus on close.
- **NotificationsPanel:** Auto-focuses the Close button on open; `Escape` returns focus to the bell button.
- **TopBar menus:** `Escape` closes menus and explicitly calls `.focus()` on the trigger via `ref`.

### Focus Indicators
Global `:focus-visible` rule provides consistent focus rings. No component uses `outline: none` without a visible alternative.

---

## 8. Screen Reader Support

### Decorative Icons
All Lucide icon components that are purely decorative receive `aria-hidden="true"`. Functional icon-only buttons always have an explicit `aria-label`.

### Loading States
- Skeleton components use `animate-pulse` (visually suggests loading).
- Actual loading state announcement uses `aria-live="polite"` or `role="status"` where needed.
- API error boundary provides a visible error message with appropriate semantic markup.

### Error Announcements
- Form validation errors appear as associated `aria-describedby` content.
- API-level errors render in `role="alert"` regions for immediate announcement.

### Route Changes
`RouteAnnouncer` (a polite `role="status"` live region) announces page transitions.

### Notifications
The `NotificationsPanel` includes a polite `aria-live` region that announces unread count when items are added. Each notification item is an `<article>` with a descriptive `aria-label`.

---

## 9. Charts & Graphs Accessibility

All charts are wrapped with `ChartContainer` (`src/components/a11y/ChartContainer.tsx`):

```tsx
<ChartContainer
  label="Evidence by Type bar chart"
  summary="Bar chart showing statistical: 8, quantitative: 12, …"
  tableData={{
    columns: [{ key: "name", label: "Type" }, { key: "value", label: "Count" }],
    rows: chartData,
  }}
>
  <ResponsiveContainer>…</ResponsiveContainer>
</ChartContainer>
```

### What ChartContainer provides
- `role="img"` on the chart wrapper
- `aria-label` with the chart title
- `aria-describedby` pointing to a visually-hidden summary paragraph
- A "View as data table" toggle button that expands a fully accessible `<table>`
- The data table uses `<th scope="col">` for column headers

### KnowledgeGraph
- SVG has `role="img"` and `aria-label="Knowledge graph"`
- Individual nodes have `role="button"`, `tabIndex={0}`, `aria-pressed`, `aria-label` with type + name + confidence
- A selected-node info panel uses `role="status"` / `aria-live="polite"`
- Graph controls in a `role="toolbar"` with individual `aria-label` on each button

### ProgressRing
- `role="meter"` with `aria-valuenow`, `aria-valuemin`, `aria-valuemax`, `aria-label`

---

## 10. Testing Process

### Automated Tests

Run accessibility tests via Vitest:

```bash
# In quantlab/apps/studio
pnpm test                    # All tests
pnpm test accessibility      # Accessibility tests only
pnpm test:ci                 # With coverage
```

Test file: `src/test/accessibility.test.tsx`

Covers:
- SkipNav link presence and `href`
- RouteAnnouncer live region role and attributes
- ChartContainer: `role="img"`, `aria-describedby`, table toggle, axe clean
- ProgressRing: `role="meter"`, value attributes
- Button: keyboard focusability, disabled state
- ARIA landmark structure (main, nav, banner)
- Dialog focus return to trigger
- Table row keyboard navigation (`Enter` / `Space`)
- Sortable column header keyboard activation
- Decorative icon `aria-hidden`
- CommandPalette combobox ARIA attributes

### axe-core Integration

`jest-axe` is used in tests for automated rule checking:

```tsx
import { axe, toHaveNoViolations } from "jest-axe";
expect.extend(toHaveNoViolations);

const { container } = render(<MyComponent />);
const results = await axe(container);
expect(results).toHaveNoViolations();
```

### Manual Testing Tools

Recommended browser extensions for manual auditing:
- [axe DevTools](https://www.deque.com/axe/devtools/) (Chrome / Firefox)
- [IBM Equal Access Checker](https://www.ibm.com/able/toolkit/tools/)
- [Accessibility Insights for Web](https://accessibilityinsights.io/docs/web/overview/) (Chrome)
- Browser DevTools → Accessibility tree panel

---

## 11. Manual Keyboard Navigation Checklist

Use this checklist for each release or significant UI change. Test with keyboard only (no mouse).

### Global
- [ ] Tab through the entire page without getting trapped
- [ ] Skip navigation link appears on first Tab press and moves focus to main content
- [ ] All interactive elements (links, buttons, inputs) receive visible focus ring
- [ ] `Escape` closes any open overlay and returns focus to trigger

### Sidebar
- [ ] All nav items are reachable by Tab
- [ ] Active page is announced as "current page" by screen reader
- [ ] Sidebar collapse toggle has accessible label reflecting current state
- [ ] Collapsed sidebar still shows accessible tooltips / labels

### TopBar
- [ ] Command palette button is reachable and shows keyboard shortcut
- [ ] ⌘K / Ctrl+K opens command palette from anywhere
- [ ] Theme menu opens, arrow keys work, `Escape` closes, focus returns to button
- [ ] Notifications button announces unread count
- [ ] User menu opens, items are keyboard navigable, `Escape` closes

### Command Palette
- [ ] Opens via button click or ⌘K
- [ ] Input is auto-focused on open
- [ ] Typing filters results live
- [ ] Arrow keys navigate the result list
- [ ] `Enter` executes the selected command
- [ ] `Escape` closes and returns focus to the trigger element

### Evidence Explorer
- [ ] Search input is focusable and has accessible label
- [ ] `/` shortcut focuses search when not in an input
- [ ] Filter pills toggle with Space / Enter and announce pressed state
- [ ] Advanced filter section toggle announces expanded state
- [ ] Date inputs have visible labels
- [ ] Table column headers sort on Enter / Space
- [ ] Table rows are focusable and open on Enter
- [ ] Compare / Open action buttons have distinct aria-labels per row

### Knowledge Explorer
- [ ] Graph canvas nodes receive Tab focus
- [ ] `Enter` / `Space` selects a node and announces it via live region
- [ ] Zoom, reset, and minimap toggle buttons are keyboard accessible
- [ ] "View as data table" toggle reveals table without page reload

### Research Journey
- [ ] Stepper steps are focusable; active step announced as "current step"
- [ ] Locked steps cannot be activated
- [ ] `Escape` closes the journey and returns focus
- [ ] Step transition announces new step via page title

### Notifications Panel
- [ ] Opens, close button is auto-focused
- [ ] Individual mark-as-read buttons have specific accessible labels
- [ ] `Escape` closes panel and returns focus to bell button
- [ ] "Mark all read" button is keyboard accessible

### Charts & Graphs (Dashboard)
- [ ] Each chart region is announced as an image with a label
- [ ] "View as data table" button is keyboard reachable
- [ ] Data table is fully navigable by keyboard

---

## 12. Known Limitations

| ID | Description | Severity | Mitigation |
|----|-------------|----------|-----------|
| L-001 | Evidence Relationship Graph drag-to-reposition nodes is not keyboard accessible | Medium | Nodes are keyboard selectable; drag is a progressive enhancement only |
| L-002 | KnowledgeGraph minimap has no keyboard equivalent for viewport panning | Low | Main graph view is fully keyboard operable; minimap is decorative |
| L-003 | Recharts SVG tooltip is not announced via screen reader on keyboard focus | Low | All chart data is accessible via the "View as data table" toggle |
| L-004 | iOS / TalkBack support for complex SVG graphs is partial | Medium | Data table fallback provides full accessibility on mobile assistive tech |
| L-005 | Complex multi-select dropdowns (FilterBar) do not implement full ARIA combobox pattern | Medium | Checkboxes within a labelled fieldset are used as keyboard-accessible alternative |
| L-006 | Color contrast for `text-disabled` on `surface-0` is ~1.8:1 | Info | WCAG 2.2 SC 1.4.3 explicitly exempts disabled UI components |

---

## 13. Change Log

| Date | Version | Change | Reference |
|------|---------|--------|-----------|
| 2026-08 | RB-004 | Full WCAG 2.2 AA remediation: skip nav, reduced motion, route announcer, ARIA landmarks, chart accessibility, notifications live region, focus return patterns, automated tests | A11Y-AUDIT-001 |
| 2026-08 | M013 | Initial accessibility audit completed | A11Y-AUDIT-001 |

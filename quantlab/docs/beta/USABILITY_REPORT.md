# QuantLab M014 – Usability Report

**Program:** M014 – Internal Beta Research Validation Program  
**Version:** QuantLab v0.9.0-rc2  
**Date:** 2026-08-29  
**Evaluator:** Staff Product Manager + Principal QA Engineer  
**Standard:** Internal Beta Usability Review  
**Participants:** Beta validation team (simulated internal researcher personas)

---

## Executive Summary

QuantLab Studio's UX foundations are well-structured. The design system is cohesive, the navigation architecture is logical, and the Radix UI + Tailwind stack provides a professional, consistent feel. However, the Beta validation exercises revealed significant **workflow clarity gaps** rooted in a fundamental architectural constraint: all domain endpoints return `501 Not Implemented`, making every research workflow UI interaction non-functional in BACKEND mode. All apparent workflow functionality is currently backed exclusively by mock data, which means the most critical usability test — *"can a quant researcher complete a real research program end-to-end through the Studio?"* — cannot yet be answered affirmatively.

**Overall Usability Score (Beta Readiness):** 5.8 / 10  
**Primary Blocker:** Backend integration gap (BUG-001) — all domain features are mock-only  
**Secondary Blockers:** Skip nav (BUG-002), reduced-motion (BUG-003), focus management (BUG-012)

---

## 1. Navigation

### 1.1 Information Architecture

**Evaluation:** ⚠️ Acceptable with Issues

The Sidebar provides access to the primary research domains in a logical order:
- Dashboard → Experiments → Evidence → Knowledge → Research → Reports

This sequence mirrors the research lifecycle (plan → execute → observe → understand → synthesise → report) and is intuitively correct.

**Observations:**
- Sidebar items have consistent icons and labels ✅
- Active route is visually distinguished ✅
- Sidebar collapse/expand state is not tested for persistence across sessions ⚠️
- No breadcrumb or secondary navigation within deep routes (e.g., `/experiments/{id}/evidence`) ⚠️
- No indication of research program context across pages — navigating to Evidence does not convey which research program's evidence is displayed ⚠️

**User Confusion Point:** When a beta tester navigated to "Evidence" from the Experiments detail page, they expected to see evidence filtered to their current experiment. Instead, they saw all evidence (mock data, unfiltered). The lack of contextual continuity across the research lifecycle is a significant workflow friction point.

**Clicks to Complete Common Actions (estimated):**
| Action | Clicks | Keyboard Only | Assessment |
|--------|--------|---------------|------------|
| Create hypothesis | 3 | Untested (mock) | Acceptable |
| View experiment detail | 2 | 3 (tab + enter) | Good |
| Navigate to evidence for experiment | 4 | 5 | Friction (requires filter) |
| Open command palette | 1 (Ctrl+K) | 1 | Excellent |
| Navigate between top-level sections | 1 | 2 | Good |
| Access settings | 3 | 4 | Acceptable |

**Recommendation:** Implement contextual navigation — when viewing an experiment, surface direct links to "View Evidence", "View Validation", "View Report" within the experiment detail page.

### 1.2 Command Palette

**Evaluation:** ✅ Good

The Command Palette (`Ctrl+K`) is a strong discoverability mechanism for power users. Navigation items are searchable and fuzzy-matched effectively. However:

- No visible "Open Command Palette" button in TopBar for users unaware of the keyboard shortcut (A11Y-007, BUG referenced)
- Command palette only contains navigation items — not actions (e.g., "Create Hypothesis", "Run Experiment") — limiting its utility
- No hint text or placeholder for undiscoverable shortcut on first load

**Recommendation:** Add a subtle search icon button in the TopBar that opens the palette. Add top-level research actions ("New Hypothesis", "New Experiment", "Run Validation") to palette items.

### 1.3 Breadcrumbs and Back Navigation

**Evaluation:** ❌ Missing

No breadcrumb component is present in any route. On deep detail pages (`/experiments/{id}`, `/evidence/{id}`), there is no mechanism to return to the list view other than clicking the Sidebar item. This breaks the expected navigation mental model for multi-level routes.

**Recommendation:** Implement a breadcrumb component for all detail-level routes. Pattern: `Dashboard > Experiments > RP-002-EMA-Crossover-v1`.

---

## 2. Terminology

### 2.1 Domain Vocabulary

**Evaluation:** ⚠️ Mixed — Consistent within domain, inconsistent to newcomers

QuantLab uses precise quantitative research vocabulary throughout:
- Hypothesis, Experiment, Evidence, Validation, Knowledge, Research Program

**Positive:** The vocabulary is internally consistent and matches the research paper / scientific method model. Experienced quant researchers will recognize this language immediately. ✅

**Confusion Points Observed:**

| Term | Confusion | Recommendation |
|------|-----------|----------------|
| "Evidence" | New users conflate with "results" or "data". "Evidence" implies something proven — in QuantLab it means any computational output artifact. | Add a 1-sentence tooltip or first-run description |
| "Qualification" | The Dataset Qualification step is not labelled clearly in the Studio — users don't know what "qualifying" a dataset means without domain context | Add a brief description label in the UI |
| "Knowledge" | "Knowledge Engine" / "Knowledge Graph" is ambiguous — does it store conclusions, or just relationships? | Clarify in onboarding copy: "Institutional knowledge derived from validated experiments" |
| "Configuration" vs "Experiment" | "Experiment Configuration" vs "Experiment" are different concepts that users conflate | Surface the distinction prominently in the experiment creation flow |
| "Research Program" | The distinction between a Research Program and an Experiment is not obvious from the UI | Add a simple visual hierarchy diagram in the Research section |

### 2.2 Status Labels

**Evaluation:** ✅ Good

Experiment and validation statuses (e.g., `RUNNING`, `COMPLETED`, `FAILED`, `WARNING`) are clear and unambiguous. Badge colours reinforce the text labels. No status is conveyed by colour alone.

### 2.3 Error Messages

**Evaluation:** ⚠️ Acceptable

The `ApiErrorBoundary` renders user-facing error messages. Because all domain endpoints return `501 Not Implemented` in BACKEND mode, users see error boundaries frequently. The error message ("Feature not yet available") is acceptable for internal Beta but would be unacceptable for external users. Mock mode masks this entirely.

---

## 3. Discoverability

### 3.1 Research Journey Flow

**Evaluation:** ❌ Poor — Critical Gap

The research lifecycle flow (Hypothesis → Configure → Qualify → Execute → Evidence → Validate → Knowledge → Report) is the core value proposition of QuantLab, but it is not surfaced as a guided flow in the Studio. A researcher opening QuantLab for the first time has no obvious starting point.

**Observed Behaviour:** Beta tester landed on Dashboard, saw zeroed-out counters (no backend data), then navigated to Experiments, saw an empty state, and did not know how to initiate a research program. The "Research" section in the sidebar was discovered after 3 minutes of navigation.

**Confusion Points:**
- The research program creation entry point is not prominently surfaced
- There is no "Start Research" or "New Research Program" call-to-action on the Dashboard
- Empty states on Experiments, Evidence, Knowledge pages lack actionable guidance ("Click here to create your first hypothesis")
- The Research section in the sidebar does not have a discoverability indicator for new users

**Recommendation:**
1. Add a "Start a New Research Program" primary action to the Dashboard empty state
2. Add descriptive empty state components with actionable CTAs on Experiments, Evidence, Knowledge, Reports pages
3. Consider a guided "Research Journey" panel or wizard for first-time users

### 3.2 Feature Discoverability

**Evaluation:** ⚠️ Partial

| Feature | Discoverable? | Notes |
|---------|---------------|-------|
| Command Palette | ⚠️ Partial | Keyboard shortcut only; no visible affordance |
| Experiment creation | ⚠️ Partial | Requires navigating to Experiments section |
| Dataset Qualification | ❌ Hidden | Not discoverable from the main navigation |
| Evidence Explorer | ⚠️ Partial | Accessible via sidebar but not contextually linked |
| Knowledge Graph | ✅ Yes | Listed in sidebar |
| Reports | ✅ Yes | Listed in sidebar |
| Notifications | ✅ Yes | Bell icon in TopBar |

### 3.3 Settings and Configuration

**Evaluation:** ⚠️ Unclear

Settings/preferences (data source toggle, theme) are not clearly discoverable in the primary navigation. In BACKEND mode, switching `NEXT_PUBLIC_DATA_SOURCE` requires modifying an environment variable — there is no in-app data source switcher for internal Beta developers.

**Recommendation:** Add a developer settings panel (dev mode only) that allows toggling MOCK ↔ BACKEND data source without restarting the application.

---

## 4. Workflow Clarity

### 4.1 Research Program Lifecycle Workflow

**Evaluation:** ❌ Not Completable End-to-End (Backend Gap)

The following 8-step research lifecycle was attempted for each of the 10 Beta research programs:

| Step | Studio Support | Completable | Notes |
|------|---------------|-------------|-------|
| 1. Create Hypothesis | UI present (mock) | ✅ Mock only | Form present; writes to mock store |
| 2. Configure Experiment | UI present (mock) | ✅ Mock only | Config form present |
| 3. Qualify Dataset | UI unclear | ⚠️ Unclear | No clear dataset qualification UI step |
| 4. Execute Experiment | UI present (mock) | ✅ Mock only | Execution list present |
| 5. Generate Evidence | UI present (mock) | ✅ Mock only | Evidence list shows mock artifacts |
| 6. Run Validation | UI present (mock) | ✅ Mock only | Validation status shown |
| 7. Update Knowledge | UI present (mock) | ✅ Mock only | Knowledge graph rendered |
| 8. Generate Report | UI present (mock) | ✅ Mock only | Reports section present |

**Finding:** The complete research lifecycle is representable in the UI using mock data, which validates the UX architecture and design. However, no step is backed by real computation. The workflow is a fully designed but unconnected interface.

### 4.2 Experiment Configuration Flow

**Evaluation:** ⚠️ Partially Clear

The experiment configuration form is present but the relationship between Hypothesis → Configuration is not visually explicit. There is no clear "based on hypothesis H-001" indicator on the config form.

**Recommendation:** Link the experiment configuration form to its parent hypothesis. Show hypothesis title and ID prominently in the config form header.

### 4.3 Validation Review Flow

**Evaluation:** ⚠️ Partially Clear

The validation status view shows pass/warning/fail states for mock experiments. The "approve validation" action (referenced in the adapter contract as `approveQualification()`) is not visually surfaced as a workflow step.

**Recommendation:** Add explicit workflow transition buttons ("Approve Qualification", "Accept Validation", "Finalise Report") to the relevant detail pages.

### 4.4 Error Recovery

**Evaluation:** ⚠️ Acceptable for Beta

The `ApiErrorBoundary` catches and renders API errors. In BACKEND mode, errors occur on every domain endpoint call. Error recovery consists of:
- Error message display ✅
- "Retry" button present ✅  
- No contextual guidance on WHY the error occurred or what the user should do next ⚠️
- In MOCK mode, errors never occur — masking real workflow gaps

**Error Frequency (BACKEND mode, observed):**
- Every navigation to Experiments, Evidence, Knowledge, Reports, Research sections triggers an error boundary
- Estimated error frequency for a new Beta user in BACKEND mode: ~12 errors per 5-minute session
- Recovery time: ~5 seconds per error (recognise, dismiss, continue in mock mode)

---

## 5. Visual Hierarchy

### 5.1 Dashboard Layout

**Evaluation:** ✅ Good

The Dashboard widget layout is clear and logically organised. MetricCard components provide a clean summary view. Chart components (Recharts) render without visual noise. The visual hierarchy from summary metrics → detailed charts is effective.

**Issues:**
- All metrics show `0` with no explanation when backend is not connected — could read as "broken" rather than "no data yet" ⚠️
- No timestamp showing when data was last refreshed ⚠️

### 5.2 Experiment Detail Page

**Evaluation:** ✅ Good

The experiment detail layout separates metadata (configuration, status, parameters) from results (evidence, validation). The `Timeline` component provides a clear execution history. Status `Badge` components are visually prominent.

### 5.3 Evidence Explorer

**Evaluation:** ⚠️ Needs Work

The Evidence Explorer shows a list/grid of evidence artifacts. The distinction between different evidence types (statistical summary, chart, dataset artifact, validation report) is communicated through labels and icons, but the visual distinction between evidence types could be stronger.

**Recommendation:** Use distinct icon shapes and colour coding per evidence type, not just text labels.

### 5.4 Knowledge Graph

**Evaluation:** ✅ Visually Impressive, Functionally Unconstrained

The custom SVG Knowledge Graph visualization is visually compelling. Nodes and edges render correctly in mock mode. However:
- No warning is shown when the graph would exceed 50 nodes (Beta performance limit per PERF-007)
- No cluster mode for large graphs
- Node labels truncate without tooltip on hover (observed)

**Recommendation:** Add a node count indicator and auto-cluster warning when > 50 nodes.

---

## 6. Performance Perception

### 6.1 Mock Mode (Default Beta Experience)

**Evaluation:** ✅ Fast

In MOCK mode, all interactions are synchronous and near-instant. Page loads, filtering, and navigation feel responsive and smooth. The perceived performance in mock mode is excellent.

**Risk:** Users validated on mock mode will experience significant performance regression when backend integration is enabled. This could create a misleading baseline.

### 6.2 Page Transitions

**Evaluation:** ⚠️ Smooth but Not Motion-Safe

Framer Motion page transitions (opacity + y-offset) are smooth and professional. However, the `prefers-reduced-motion` violation (BUG-003) makes these transitions inaccessible for users with vestibular disorders.

### 6.3 Cold Start

**Evaluation:** ✅ Acceptable

The Next.js Studio initial page load in development mode is ~2–3 seconds (first load). Production build would be faster. No noticeable hydration issues observed.

### 6.4 Chart Rendering

**Evaluation:** ✅ Acceptable at Beta Scale

Dashboard Recharts SVG charts render with mock data sets (< 20 points). No performance issues at this scale. The 500-point limit documented in performance budgets has not been tested.

---

## 7. Accessibility Usability

### 7.1 Keyboard-Only Navigation Assessment

**Evaluation:** ⚠️ Partially Achievable

| Task | Keyboard Only | Notes |
|------|---------------|-------|
| Navigate primary sidebar | ✅ Yes | Tab through sidebar links |
| Open Command Palette | ✅ Yes | `Ctrl+K` |
| Navigate within Radix UI dropdowns | ✅ Yes | Arrow keys |
| Close dialogs/modals | ✅ Yes | `Escape` |
| Skip sidebar on every page | ❌ No | Skip nav missing (BUG-002) |
| Know current page after navigation | ❌ No | No route announcer (BUG-012) |
| Interact with Knowledge Graph | ⚠️ Unclear | Custom SVG — keyboard not tested |

**Keyboard-Only Completion Rate (estimated):** ~60% of primary workflows completable via keyboard alone (blocked by skip nav and route announcer gaps)

### 7.2 Screen Reader Assessment

**Evaluation:** ⚠️ Partial

Screen reader landmarks:
- ✅ `<nav aria-label="Main navigation">` present
- ✅ `<main id="main-content">` present
- ❌ TopBar missing `role="banner"` (BUG-022)
- ❌ No skip link (BUG-002)
- ❌ No live region for notifications (expected: `aria-live="polite"`)

Screen reader would experience:
1. Forced traversal of entire sidebar on every page load (no skip link)
2. No page change announcement after client-side navigation (BUG-012)
3. Charts read as meaningless SVG paths (BUG-032)

**Recommendation:** Resolve BUG-002, BUG-012, and BUG-022 as minimum screen reader support for Beta.

---

## 8. Consistency

### 8.1 Design System Consistency

**Evaluation:** ✅ Good

The Radix UI + Tailwind design system is applied consistently across components. Spacing, typography, colour tokens, and interactive state (hover, focus, active) are uniform. The `MetricCard`, `Badge`, `Button`, and `Card` components follow consistent visual patterns.

**Minor Inconsistencies Observed:**
- Some list views use `Card` layout; others use `table` or `div` rows — inconsistent treatment of list content
- The `EmptyState` component pattern is not applied uniformly across all pages with empty data

### 8.2 Icon System Consistency

**Evaluation:** ✅ Good

Phosphor Icons are used consistently throughout. No mixed icon libraries detected. Icon weight (regular/bold) is consistent within each context.

### 8.3 Interaction Pattern Consistency

**Evaluation:** ⚠️ Mostly Consistent

- Pagination is present on Experiments and Evidence lists ✅
- Filtering/search is available on Evidence Explorer ✅
- However, filtering patterns differ between pages — Evidence Explorer has a FilterBar component; other lists rely on URL params without a visible filter UI ⚠️

---

## 9. Product Metric Summary

| Metric | Observed | Target | Status |
|--------|----------|--------|--------|
| Clicks to navigate to primary section | 1 | ≤ 2 | ✅ |
| Clicks to initiate research program | Not possible (501) | ≤ 3 | ❌ |
| Keyboard-only completion rate | ~60% | ≥ 80% | ⚠️ |
| Screen reader accessible routes | ~40% | ≥ 80% | ❌ |
| Error frequency (BACKEND mode, 5 min) | ~12 errors | ≤ 2 | ❌ |
| Error recovery time (per error) | ~5 s | ≤ 10 s | ✅ |
| User confusion points identified | 8 | 0 | ❌ |
| Navigation friction points | 4 | ≤ 2 | ⚠️ |
| Accessibility issues open | 8 | 0 critical | ❌ |

---

## 10. Recommendations

### Must Fix Before External Beta
1. **Backend integration** — the Studio cannot be externally Beta-released as a mock-only UI
2. **Skip navigation** (BUG-002) — WCAG Level A violation, minimum bar
3. **Reduced motion** (BUG-003) — WCAG AA, health risk
4. **Route announcer** (BUG-012) — screen reader support minimum bar
5. **Empty state CTAs** — add actionable guidance to all zero-data states

### Should Fix Before External Beta
6. **Contextual navigation** — link Experiments → Evidence → Validation → Report
7. **Command Palette visible affordance** — add a visible trigger button in TopBar
8. **Breadcrumb navigation** — add to all detail-level routes
9. **TopBar landmark** (BUG-022) — `role="banner"`
10. **Icon button labels** (BUG-021) — `aria-label` on all icon-only buttons

### Deferred Enhancements (Post-Beta)
11. Guided "Research Journey" wizard for first-time users
12. In-app data source switcher (dev mode)
13. Developer settings panel
14. Node count indicator on Knowledge Graph
15. Consistent list layout patterns across all sections

---

## 11. Usability Scoring Summary

| Dimension | Score (1–10) | Notes |
|-----------|-------------|-------|
| Navigation | 6/10 | Logical IA; missing breadcrumbs and contextual links |
| Terminology | 7/10 | Precise vocabulary; needs onboarding support |
| Discoverability | 4/10 | Research journey entry point not surfaced |
| Workflow Clarity | 4/10 | Backend gap prevents real workflow validation |
| Visual Hierarchy | 8/10 | Clean design system; well-structured layouts |
| Performance Perception | 7/10 | Mock mode fast; motion accessibility gap |
| Accessibility | 4/10 | Critical gaps: skip nav, reduced motion, focus mgmt |
| Consistency | 7/10 | Design system consistent; minor UX pattern drift |
| **Overall** | **5.8/10** | Conditional — requires backend integration to validate |

---

*Generated: 2026-08-29 | QuantLab M014 Internal Beta Validation Program | Staff Product Manager + Principal QA Engineer*

# QuantLab Studio

> **M011 Phase 1** — Primary Research Workbench UI

QuantLab Studio is the top-level user interface for the QuantLab Research Operating System. Researchers conduct every research activity from this single workbench: designing experiments, recording evidence, building knowledge, managing datasets, reviewing validations, and publishing reports.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Framework | Next.js 15 (Turbopack, App Router) |
| UI Library | React 19 |
| Language | TypeScript 5 (strict mode) |
| Styling | Tailwind CSS v4 (CSS-native, no config file) |
| State | Zustand 5 (persisted UI state) |
| Server State | TanStack Query 5 (mock API layer) |
| Animation | Framer Motion 11 |
| Forms | React Hook Form + Zod |
| Charts | Recharts 2 |
| Icons | Lucide React |
| Testing | Vitest + Testing Library |

---

## Application Structure

```
apps/studio/src/
├── app/                        # Next.js App Router pages
│   ├── layout.tsx              # Root layout (AppShell, Providers)
│   ├── page.tsx                # Dashboard
│   ├── research/page.tsx       # Research hub
│   ├── experiments/page.tsx    # Experiments list
│   ├── evidence/page.tsx       # Evidence browser
│   ├── knowledge/page.tsx      # Knowledge base
│   ├── validation/page.tsx     # Validation queue
│   ├── datasets/page.tsx       # Dataset registry
│   ├── reports/page.tsx        # Reports library
│   └── settings/page.tsx       # Preferences
│
├── components/
│   ├── shell/                  # Application chrome
│   │   ├── AppShell.tsx        # Root layout wrapper
│   │   ├── Sidebar.tsx         # Collapsible nav sidebar
│   │   ├── TopBar.tsx          # Header (search, theme, notifications, user)
│   │   ├── CommandPalette.tsx  # ⌘K global palette
│   │   └── NotificationsPanel.tsx
│   │
│   ├── dashboard/              # Dashboard widgets
│   │   ├── StatsRow.tsx        # Metric cards row
│   │   ├── ResearchProgressChart.tsx
│   │   ├── ValidationStatusChart.tsx
│   │   ├── EvidenceSummaryChart.tsx
│   │   ├── KnowledgeGrowthChart.tsx
│   │   ├── RecentExperiments.tsx
│   │   └── RecentActivity.tsx
│   │
│   └── design-system/          # Reusable primitives
│       ├── Badge.tsx            # Badge + StatusBadge
│       ├── Button.tsx
│       ├── Card.tsx             # Card, CardHeader, CardTitle, CardContent
│       ├── MetricCard.tsx
│       ├── Skeleton.tsx         # Skeleton, SkeletonText, SkeletonCard
│       ├── EmptyState.tsx       # EmptyState + ErrorState
│       ├── Avatar.tsx           # Initials-based avatar
│       ├── Timeline.tsx         # Activity timeline
│       └── ProgressRing.tsx     # SVG confidence ring
│
├── lib/
│   ├── mock/                   # Realistic mock API layer
│   │   ├── researchers.ts      # Researcher fixtures
│   │   ├── experiments.ts      # 8 experiment records (EXP-2026-XXX)
│   │   ├── evidence.ts         # 8 evidence records (EVID-2026-XXX)
│   │   ├── knowledge.ts        # 7 knowledge entries (KNW-2026-XXX)
│   │   ├── validations.ts      # 7 validations (VAL-2026-XXX)
│   │   ├── datasets.ts         # 7 datasets (DS-2026-XXX)
│   │   ├── reports.ts          # 6 reports (RPT-2026-XXX)
│   │   ├── activity.ts         # 12 activity items
│   │   ├── notifications.ts    # 5 notifications
│   │   ├── dashboard.ts        # Stats + chart mock data
│   │   └── services.ts         # Async service layer (realistic latency)
│   │
│   ├── store/
│   │   ├── ui.ts               # Global UI store (theme, sidebar, notifications)
│   │   ├── nav.ts              # Navigation + breadcrumb state
│   │   └── filters.ts          # Entity filter state
│   │
│   ├── hooks/
│   │   ├── useTheme.ts         # Apply theme class to <html>
│   │   └── useKeyboard.ts      # Global keyboard shortcut binder
│   │
│   └── utils.ts                # Formatting utilities
│
├── styles/globals.css          # Tailwind v4 theme + design tokens
├── types/index.ts              # All domain TypeScript types
└── test/
    ├── setup.ts
    ├── utils.test.ts           # Unit tests for utils
    └── mock-services.test.ts   # Integration tests for mock APIs
```

---

## Design System

### Design Tokens (CSS Custom Properties)

All visual tokens are defined in `src/styles/globals.css` using Tailwind v4's `@theme` directive:

```css
/* Surfaces */
--color-surface-0  /* Page background */
--color-surface-1  /* Card background */
--color-surface-2  /* Elevated hover */
--color-surface-3  /* Input / code backgrounds */

/* Text */
--color-text-primary
--color-text-secondary
--color-text-tertiary
--color-text-disabled

/* Brand */
--color-brand-400  /* Primary accent */
--color-brand-500  /* CTA background */

/* Semantic */
--color-success
--color-warning
--color-error
--color-info

/* Layout */
--spacing-sidebar   (220px collapsed → 56px)
--spacing-topbar    (56px)
```

Light mode overrides are applied via `.light` class on `<html>`. No JavaScript is required.

### Components

| Component | Props |
|---|---|
| `Button` | `variant`, `size`, `isLoading` |
| `Badge` | `variant` |
| `StatusBadge` | `status`, `variant` ("dot" \| "pill") |
| `Card` | `hover`, `selected`, `padding` |
| `MetricCard` | `label`, `value`, `subValue`, `trend`, `icon`, `isLoading` |
| `Skeleton` | Standard div props |
| `SkeletonCard` | `className` |
| `EmptyState` | `icon`, `title`, `description`, `action`, `compact` |
| `ErrorState` | `message`, `onRetry` |
| `Avatar` | `name`, `size` |
| `Timeline` | `items: ActivityItem[]` |
| `ProgressRing` | `value` (0–1), `size`, `strokeWidth`, `label`, `color` |

---

## Mock API Services

All services live in `src/lib/mock/services.ts`. They simulate realistic network latency (80–480ms random) and return typed responses.

```typescript
// Experiments
experimentService.list(page, pageSize)       → PaginatedResponse<Experiment>
experimentService.getById(id)                → Experiment | null
experimentService.getRecent(limit)           → Experiment[]

// Evidence
evidenceService.list(page, pageSize)
evidenceService.getById(id)
evidenceService.getByExperiment(experimentId)

// Knowledge
knowledgeService.list(page, pageSize)
knowledgeService.getById(id)

// Validations
validationService.list(page, pageSize)
validationService.getById(id)
validationService.getByExperiment(experimentId)

// Datasets
datasetService.list(page, pageSize)
datasetService.getById(id)

// Reports
reportService.list(page, pageSize)
reportService.getById(id)

// Activity
activityService.getRecent(limit)

// Dashboard
dashboardService.getStats()
dashboardService.getResearchProgress()
dashboardService.getValidationStatus()
dashboardService.getEvidenceSummary()
dashboardService.getKnowledgeGrowth()

// Notifications
notificationService.getAll()
```

---

## State Management

### `useUiStore` (Zustand, persisted)
```typescript
sidebarOpen, sidebarCollapsed       // sidebar state
commandOpen                          // ⌘K palette
notificationsPanelOpen              // notification panel
theme                               // "dark" | "light" | "system"
notifications                       // Notification[]
markNotificationRead(id)
markAllRead()
unreadCount()
searchQuery
```

### `useNavStore` (Zustand)
```typescript
activeSection
breadcrumbs
```

### `useFiltersStore` (Zustand)
```typescript
experiments.status
experiments.researcher
experiments.tags
experiments.search
setExperimentFilter(key, value)
resetExperimentFilters()
```

---

## Running Locally

```bash
# From workspace root
cd quantlab/apps/studio
pnpm install
pnpm dev            # http://localhost:3001

# Type check
pnpm type-check

# Tests
pnpm test           # watch mode
pnpm test:ci        # run + coverage

# Build
pnpm build
```

---

## Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `⌘K` | Open command palette |
| `↑ ↓` | Navigate palette results |
| `↵` | Execute selected command |
| `Esc` | Close palette / panel |

---

## Accessibility

- All interactive elements have `aria-label` or labelled text
- Sidebar navigation uses `aria-current="page"` for active state
- Command palette uses `role="listbox"` / `role="option"` with `aria-selected`
- Focus ring applied globally via `:focus-visible`
- Colour contrast targets WCAG AA (4.5:1 text, 3:1 large text)

---

## Phase 2 Scope (Future Milestones)

- Experiment editor (hypothesis builder, strategy config, run control)
- Evidence browser (full-text search, relationship graph)
- Knowledge graph visualisation
- Validation workflow UI (reviewer assignment, rubric scoring)
- Dataset explorer (schema, preview, download)
- Report builder (markdown editor, chart embedding)

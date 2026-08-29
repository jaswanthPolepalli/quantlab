# Performance Report — QuantLab RC1 → Beta

**Document:** PERF-AUDIT-001  
**Milestone:** M013 – System Architecture & Release Readiness Audit  
**Auditor:** Performance Engineer  
**Date:** 2026-08  
**Status:** Final  

---

## 1. Executive Summary

QuantLab's performance profile is appropriate for an internal research tool at Beta stage. No catastrophic bottlenecks are detected. The platform currently defaults to mock data (no network I/O), so real backend performance budgets cannot be measured end-to-end until domain API endpoints are implemented (M013+). This report establishes **baseline budgets** and identifies the highest-risk items for Beta scalability.

---

## 2. Backend Performance

### 2.1 Cold Start

| Metric | Target | Notes |
|--------|--------|-------|
| FastAPI app cold start | < 2 s | `lifespan` only calls `configure_logging` and `get_settings` — negligible |
| Python virtual env activation | < 0.5 s | dev only; not production concern |
| DuckDB/Polars import | ~0.5–1.0 s | Large C extension; acceptable for server process |

**Assessment:** Cold start is acceptable. DuckDB and Polars are declared as runtime dependencies but not yet used (health endpoints only). Once domain endpoints use DuckDB/Polars, the server import budget will increase. Consider lazy-importing DuckDB inside route handlers until warm-up cost has been profiled.

### 2.2 API Response Latency Targets

The following budgets are established for M013 domain endpoints:

| Endpoint | P50 Target | P99 Target | Notes |
|----------|-----------|-----------|-------|
| `GET /api/v1/health` | < 5 ms | < 20 ms | In-memory response only |
| `GET /api/v1/health/ready` | < 5 ms | < 20 ms | No dependency checks yet |
| `GET /api/v1/experiments` (list) | < 50 ms | < 200 ms | In-process filesystem scan |
| `GET /api/v1/experiments/:id` | < 20 ms | < 100 ms | Single file read |
| `GET /api/v1/evidence` (list) | < 80 ms | < 300 ms | Filesystem traversal |
| `GET /api/v1/knowledge` (graph) | < 150 ms | < 500 ms | In-memory graph traversal |
| `GET /api/v1/dashboard/stats` | < 100 ms | < 400 ms | Aggregation across stores |

### 2.3 Memory Footprint

| Component | Expected Budget |
|-----------|----------------|
| FastAPI baseline (no DuckDB) | ~40–60 MB RSS |
| With DuckDB + Polars imported | ~120–200 MB RSS |
| Per-request overhead | < 1 MB |

**Finding [PERF-001]:** `duckdb` and `polars` are declared as runtime dependencies in `services/api/pyproject.toml` but not yet imported anywhere in source. They inflate the container image and memory footprint for no current benefit. **Recommendation:** Move to `[project.optional-dependencies]` until actually used, or add a `# noqa` import in main to make the dependency explicit.

### 2.4 Registry Lookup Latency

Python domain packages use `threading.Lock`-protected in-memory registries.

| Operation | Expected Latency | Notes |
|-----------|----------------|-------|
| `ExperimentRegistry.register()` | < 0.01 ms | Lock + dict write |
| `EvidenceRegistry.get()` | < 0.01 ms | Lock + dict read |
| `KnowledgeRegistry.list()` | < 0.05 ms | Lock + list comprehension |

No performance concerns in the registry layer for expected Beta volumes (< 10K entries).

### 2.5 Event Dispatch Latency

The kernel `EventDispatcher` fires events synchronously for all registered subscribers.

**Finding [PERF-002]:** No async dispatch or throttling exists. At high event volume (e.g., bulk evidence ingestion), the dispatcher will block the calling thread. For Beta with small datasets this is acceptable, but a fan-out budget should be established.

**Budget:** Event dispatch with ≤ 10 subscribers: < 1 ms per event.

### 2.6 Evidence Lookup Latency

`EvidenceStore` scans the filesystem using `Path.glob()`.

**Finding [PERF-003]:** There is no in-memory index or cache for the evidence store. For a research program with thousands of evidence files, `store.list()` or `search()` will incur O(N) filesystem operations. 

**Budget for Beta:** < 500 evidence files per research program. Beyond that, a DuckDB-backed index should be introduced.

### 2.7 Knowledge Graph Generation

`KnowledgeGraph` holds an in-memory adjacency structure.

**Budget for Beta:** < 1,000 nodes/edges; graph traversal < 50 ms.

---

## 3. Frontend Performance

### 3.1 Bundle Size Analysis (Estimated)

| Package | Approx. Size (gzipped) |
|---------|----------------------|
| Next.js runtime | ~90 KB |
| React + React DOM | ~45 KB |
| TanStack Query | ~15 KB |
| Recharts | ~60 KB |
| Framer Motion | ~40 KB |
| Radix UI (all primitives) | ~35 KB |
| Zustand | ~2 KB |
| cmdk (command palette) | ~8 KB |
| Phosphor Icons (tree-shaken) | ~10–30 KB |
| **Total estimated first-load JS** | **~305–325 KB gzipped** |

**Finding [PERF-004]:** `recharts` (~60 KB gzipped) is imported statically in dashboard and chart components. The `next.config.ts` correctly lists `recharts` in `optimizePackageImports`, which reduces module resolution overhead. However, charts on non-dashboard pages (evidence timeline, knowledge graph) still pull Recharts into the main bundle.

**Recommendation:** Use `next/dynamic` with `ssr: false` for `RelationshipGraph`, `KnowledgeGraph`, and chart components that are not above the fold.

**Finding [PERF-005]:** No frontend coverage floor is set in CI (`vitest.config.ts` excludes coverage thresholds; CI only runs coverage but does not enforce a minimum). This means bundle size regressions introduced via new dependencies will not be caught by CI.

**Recommendation:** Add `coverageThreshold` of 75% to `vitest.config.ts` for Beta.

### 3.2 Route Bundle Budget

| Route | Target First-Load JS |
|-------|---------------------|
| `/` (dashboard) | < 350 KB |
| `/experiments` | < 200 KB (shared layout already loaded) |
| `/evidence` | < 200 KB |
| `/evidence/[id]` | < 220 KB |
| `/knowledge/graph` | < 250 KB (graph library) |
| `/research` | < 220 KB |

### 3.3 Hydration Time

**Target:** Time-to-Interactive (TTI) < 3 s on a mid-tier device (4× CPU throttle, 10 Mbps).

**Risk [PERF-006]:** The Studio uses React 19 client components extensively. The `"use client"` boundary is at the `AppShell` level, meaning the entire application shell hydrates on first load. Server Components could be leveraged for static metadata sections (sidebar labels, navigation items) to reduce hydration payload.

### 3.4 Render Count

**Finding:** TanStack Query hooks with `staleTime` defaults will cause re-fetches on window focus. Dashboard widgets (7 separate hooks in `useDashboard`) could trigger up to 7 simultaneous re-fetches.

**Recommendation:** Set `staleTime: 30_000` (30 seconds) for dashboard data and `refetchOnWindowFocus: false` for chart data that changes infrequently.

### 3.5 Graph Rendering (KnowledgeGraph, RelationshipGraph)

**Finding [PERF-007]:** `KnowledgeGraph` and `RelationshipGraph` are custom SVG/canvas implementations inside React components. No virtualization is implemented. For > 100 nodes, FPS will degrade significantly.

**Budget for Beta:** Max 50 visible nodes in graph view. Add a warning/cluster mode for > 50 nodes.

### 3.6 Command Palette Latency

`CommandPalette` uses `cmdk` with fuzzy search over navigation items.

**Assessment:** Item count is small (< 50). Latency is negligible. ✅

**Recommendation:** If search expands to experiments/evidence/knowledge items, implement debounced search with a 150 ms debounce and async results.

### 3.7 Chart Rendering

Recharts uses SVG rendering. For time-series data with > 500 points:

**Budget for Beta:** Max 500 data points per chart. Use data downsampling (LTTB algorithm) for longer datasets before passing to Recharts.

---

## 4. CI Performance

| Job | Typical Duration | Notes |
|-----|----------------|-------|
| Lint frontend | ~45 s | Acceptable |
| Lint backend | ~30 s | Acceptable |
| Type check frontend | ~60 s | Acceptable |
| Type check backend | ~40 s | Acceptable |
| Test Studio | ~90 s | Acceptable |
| Test backend | ~60 s | Acceptable |
| Test Python packages | ~180 s | All 10 packages in one venv |
| Test research packages | ~120 s | 5 packages |
| Build Studio | ~120 s | Acceptable with Turbopack |
| **Total CI (sequential worst case)** | **~12 min** | |

**Finding [PERF-008]:** The `test-pipeline` and `test-research-packages` CI jobs install packages sequentially using a single shared venv from `kernel`. If one package install fails, all downstream tests are lost. There is no parallelism at the package level.

**Recommendation (M014):** Use a matrix strategy to test each Python package independently in parallel, reducing total test time and improving failure isolation.

---

## 5. Performance Budgets Summary

| Metric | Beta Budget | Action if Exceeded |
|--------|------------|-------------------|
| FastAPI cold start | < 2 s | Profile import chain |
| API P99 latency (list endpoints) | < 300 ms | Add DuckDB index |
| Evidence store (< 500 files) scan | < 100 ms | Add in-memory cache |
| Frontend first-load JS | < 350 KB gzipped | Lazy-load heavy libs |
| Chart render (< 500 points) | < 100 ms | Downsample data |
| Knowledge graph (< 50 nodes) | < 200 ms | Cluster large graphs |
| Command palette open | < 50 ms | Always fast (cmdk) |
| Test suite total | < 15 min | Parallelise packages |

---

## 6. Deferred Until M014+

- OpenTelemetry trace spans on domain operations
- DuckDB query plan analysis
- React Profiler session recordings
- Lighthouse CI integration for bundle budgets
- Memory leak detection (long-running browser sessions)

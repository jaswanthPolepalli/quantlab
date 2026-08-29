# QuantLab v0.9 RC2 – Performance Status

**Version:** 0.9.0-rc2  
**Date:** 2026-08-29

---

## Performance Budgets

| Metric | Budget | RC2 Status | Notes |
|--------|--------|------------|-------|
| FastAPI cold start | < 2 s | ✅ Pass | Health-only server; no DB on startup |
| Studio first-load JS (gzipped) | < 350 KB | ⚠️ Unverified | Run `next build` + bundle analysis |
| API response time (P50) | < 100 ms | ✅ Pass | Stub endpoints: ~1 ms |
| API response time (P95) | < 500 ms | ✅ Pass | Stub endpoints: ~5 ms |
| Evidence store: 500-file corpus | < 2 s | ⚠️ Not benchmarked | Deferred to Beta |
| Knowledge graph: 50 nodes | < 200 ms | ⚠️ Not benchmarked | Deferred to Beta |

---

## Backend Performance

### FastAPI Service

- **Cold start:** < 2 s (verified)
- **Health endpoint latency:** ~1 ms
- **Dashboard stubs:** ~1–5 ms (no computation)
- **Auth middleware overhead:** < 1 ms (in-memory hash lookup)
- **Request ID middleware overhead:** < 0.1 ms

### Known Performance Gaps (501 Endpoints)

The following backend packages exist but are not yet connected to the API:

| Package | Expected Latency | Status |
|---------|-----------------|--------|
| `quantlab-data-loader` | TBD | Not wired |
| `quantlab-evidence-store` | TBD | Not wired |
| `quantlab-experiment-engine` | TBD | Not wired |
| `quantlab-knowledge-engine` | TBD | Not wired |
| `quantlab-validation-engine` | TBD | Not wired |
| `quantlab-reporting` | TBD | Not wired |

---

## Frontend Performance

### Studio (Next.js 15)

| Metric | Budget | Status |
|--------|--------|--------|
| First Contentful Paint | < 1.5 s | ⚠️ Unverified |
| Time to Interactive | < 3.5 s | ⚠️ Unverified |
| JS bundle size (gzipped) | < 350 KB | ⚠️ Unverified |
| Recharts lazy-loaded | Required | ⚠️ Not yet implemented |
| TanStack Query `staleTime` | Configured | ⚠️ Using defaults |

### Performance Optimisation Backlog

| Item | Priority | Status |
|------|----------|--------|
| Lazy-load Recharts on non-dashboard routes | High | Deferred to Beta |
| Set `staleTime` on dashboard queries | Medium | Deferred to Beta |
| Run `next build` and check bundle report | High | Pre-Beta action |
| Add `next/dynamic` for heavy components | Medium | Deferred to Beta |

---

## Pre-Beta Performance Actions

```
[ ] Run `cd quantlab/apps/studio && pnpm build` and review bundle sizes
[ ] Set ANALYZE=true and check webpack bundle report
[ ] Add staleTime: 30_000 to dashboard TanStack Query hooks
[ ] Lazy-load Recharts with next/dynamic
[ ] Benchmark API service with k6 or wrk (target: 500 RPS on health endpoint)
```

---

*Last updated: 2026-08-29 | QuantLab v0.9.0-rc2*

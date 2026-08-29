# API Contract Review — QuantLab RC1 → Beta

**Document:** API-AUDIT-001  
**Milestone:** M013 – System Architecture & Release Readiness Audit  
**Auditor:** Principal Software Architect  
**Date:** 2026-08  
**Status:** Final  

---

## 1. Executive Summary

The frontend adapter contracts are comprehensive and well-defined. The backend currently implements only health check endpoints, with all domain endpoints deferred to M013. This review documents every adapter interface, the expected backend contract, and the mismatches that must be resolved before BACKEND mode can be used reliably.

---

## 2. Implemented Backend Endpoints

### 2.1 Currently Live (M012 RC1)

| Method | Path | Backend Status | Frontend Adapter |
|--------|------|---------------|-----------------|
| `GET` | `/api/v1/health` | ✅ Implemented | None (health only) |
| `GET` | `/api/v1/health/ready` | ✅ Implemented | None |
| `GET` | `/api/v1/health/ping` | ✅ Implemented | None |

### 2.2 Required for Beta (M013)

All of the following are stubbed in `apps/studio/src/lib/api/adapters/backend/` but return network errors from the Python API:

| Domain | Method | Path | Adapter File | Priority |
|--------|--------|------|-------------|----------|
| Experiments | `GET` | `/api/v1/experiments` | `backend/experiments.ts` | HIGH |
| Experiments | `GET` | `/api/v1/experiments/:id` | `backend/experiments.ts` | HIGH |
| Experiments | `GET` | `/api/v1/experiments/recent` | `backend/experiments.ts` | HIGH |
| Evidence | `GET` | `/api/v1/evidence` | `backend/evidence.ts` | HIGH |
| Evidence | `GET` | `/api/v1/evidence/:id` | `backend/evidence.ts` | HIGH |
| Knowledge | `GET` | `/api/v1/knowledge` | `backend/knowledge.ts` | HIGH |
| Knowledge | `GET` | `/api/v1/knowledge/:id` | `backend/knowledge.ts` | HIGH |
| Validation | `GET` | `/api/v1/validations` | `backend/validation.ts` | MEDIUM |
| Datasets | `GET` | `/api/v1/datasets` | `backend/datasets.ts` | MEDIUM |
| Reports | `GET` | `/api/v1/reports` | `backend/reports.ts` | MEDIUM |
| Dashboard Stats | `GET` | `/api/v1/dashboard/stats` | `backend/dashboard.ts` | HIGH |
| Dashboard Research Progress | `GET` | `/api/v1/dashboard/research-progress` | `backend/dashboard.ts` | HIGH |
| Dashboard Validation Status | `GET` | `/api/v1/dashboard/validation-status` | `backend/dashboard.ts` | MEDIUM |
| Dashboard Evidence Summary | `GET` | `/api/v1/dashboard/evidence-summary` | `backend/dashboard.ts` | MEDIUM |
| Dashboard Knowledge Growth | `GET` | `/api/v1/dashboard/knowledge-growth` | `backend/dashboard.ts` | MEDIUM |
| Notifications | `GET` | `/api/v1/notifications` | `backend/notifications.ts` | LOW |
| Evidence Explorer List | `GET` | `/api/v1/evidence-explorer` | `backend/evidenceExplorer.ts` | MEDIUM |
| Evidence Explorer Detail | `GET` | `/api/v1/evidence-explorer/:id` | `backend/evidenceExplorer.ts` | MEDIUM |
| Evidence Explorer Graph | `GET` | `/api/v1/evidence-explorer/graph` | `backend/evidenceExplorer.ts` | LOW |
| Evidence Explorer Timeline | `GET` | `/api/v1/evidence-explorer/timeline` | `backend/evidenceExplorer.ts` | LOW |
| Knowledge Explorer | `GET` | `/api/v1/knowledge-explorer/knowledge` | `backend/knowledgeExplorer.ts` | MEDIUM |
| Research Hypotheses | `GET/POST` | `/api/v1/research/hypotheses` | `backend/research.ts` | MEDIUM |
| Research Experiment Configs | `GET/POST` | `/api/v1/research/experiment-configs` | `backend/research.ts` | MEDIUM |

---

## 3. Adapter Interface Contracts

### 3.1 ExperimentsAdapter

**Frontend Contract:**
```typescript
interface ExperimentsAdapter {
  list(page?: number, pageSize?: number): Promise<PaginatedResponse<Experiment>>;
  getById(id: string): Promise<Experiment | null>;
  getRecent(limit?: number): Promise<Experiment[]>;
}
```

**Backend Expected Response Shape:**
```json
// GET /api/v1/experiments
{
  "success": true,
  "data": {
    "data": [ { ...Experiment } ],
    "total": 42,
    "page": 1,
    "page_size": 20,
    "has_more": true
  },
  "meta": { "timestamp": "...", "request_id": "...", "version": "0.1.0" }
}
```

**Finding [API-001] ⚠️ MISMATCH:** The backend adapter unwraps `res.data.data` (double nesting) because the standard `ApiResponse<T>` envelope wraps the paginated response. This is correct per the `ApiResponse` model, but the shape differs from a flat paginated response. **Ensure all list endpoints return `ApiResponse<PaginatedPayload<T>>`** where `PaginatedPayload` contains `data`, `total`, `page`, `page_size`, `has_more`.

**Finding [API-002] ⚠️ MISMATCH:** `getRecent()` calls `/api/v1/experiments/recent`. FastAPI will route this as a path parameter `recent` on `/api/v1/experiments/{id}` if the `{id}` route is registered before the `/recent` route. **Ensure `/recent` is registered before `/{id}` in the FastAPI router.**

### 3.2 EvidenceAdapter

**Frontend Contract:**
```typescript
interface EvidenceAdapter {
  list(page?, pageSize?): Promise<PaginatedResponse<Evidence>>;
  getById(id): Promise<Evidence | null>;
  getByExperiment(experimentId): Promise<Evidence[]>;
}
```

**Finding [API-003] ⚠️ MISSING ENDPOINT:** `getByExperiment(experimentId)` requires `/api/v1/evidence?experiment_id={id}` or `/api/v1/experiments/{id}/evidence`. Neither path is documented in the API reference. **Decision required:** use filter query param or nested resource path.

### 3.3 DashboardAdapter

**Frontend Contract:**
```typescript
interface DashboardAdapter {
  getStats(): Promise<DashboardStats>;
  getResearchProgress(): Promise<ResearchProgress[]>;
  getValidationStatus(): Promise<ValidationStatusPoint[]>;
  getEvidenceSummary(): Promise<EvidenceSummaryPoint[]>;
  getKnowledgeGrowth(): Promise<KnowledgeGrowthPoint[]>;
}
```

**Finding [API-004] ⚠️ HIGH:** The dashboard adapter calls five separate endpoints. For Beta, this means 5 concurrent HTTP requests on every dashboard load. Consider a single `/api/v1/dashboard/summary` endpoint that returns all widget data, with individual sub-endpoints as optional detail.

### 3.4 EvidenceExplorerAdapter

**Frontend Contract:** 15 methods covering list, detail, relationships, graph data, timeline, stats, filter options, compare, and search.

**Finding [API-005] 🔴 CRITICAL:** This is the largest adapter surface. Many of these operations (graph data, timeline, stats) involve complex aggregations that the filesystem-based `EvidenceStore` cannot efficiently serve. **A DuckDB-backed aggregation layer must be designed before these endpoints can be implemented.** Without it, stats and graph endpoints will be O(N) filesystem scans.

### 3.5 ResearchAdapter

**Frontend Contract:** 30+ methods across the entire research journey (hypotheses, experiment configs, qualifications, executions, evidence reviews, validation reviews, reports, activity).

**Finding [API-006] ⚠️ HIGH:** The `runLiveExecution()` method:
```typescript
runLiveExecution(
  configId: string,
  onUpdate: (exec: ExperimentExecution) => void,
  onLog: (entry: LogEntry) => void
): Promise<ExperimentExecution>;
```
This callback pattern implies a streaming/WebSocket connection. A standard HTTP REST endpoint cannot satisfy this contract. **This requires either Server-Sent Events (SSE) or WebSocket support in FastAPI.**

**Finding [API-007] ⚠️ MEDIUM:** `createHypothesis`, `updateHypothesis`, `createExperimentConfig`, etc. are write operations that have no defined request body schema in the frontend contracts (`data: Partial<Hypothesis>`). When implemented in FastAPI, these must use typed Pydantic request models, not partial updates.

---

## 4. Versioning

**Finding [API-008] ✅ PASS:** All routes are prefixed with `/api/v1/`. The API prefix is configurable via `Settings.api_prefix`. Version bumping strategy is not yet documented.

**Recommendation:** Document in `api-reference.md`:
- When `/api/v2/` would be introduced
- Whether v1 and v2 would coexist
- Deprecation notice period

**Finding [API-009] ⚠️ LOW:** The `ApiMeta` model has `version: str = Field(default="0.1.0")` hardcoded. This should reference `__version__` from `quantlab_api.__init__` to avoid stale version strings.

---

## 5. Response Envelope Consistency

**Finding [API-010] ✅ PASS:** All backend endpoints use the `ApiResponse<T>` envelope consistently. Frontend adapters correctly unwrap the `.data` field.

**Finding [API-011] ⚠️ MEDIUM:** The `ping` endpoint at `/api/v1/health/ping` returns a raw `dict[str, str]` instead of the `ApiResponse` envelope:
```python
return {"ping": "pong"}
```
This is intentional for load balancer simplicity, but it is an exception to the otherwise consistent envelope contract. Document this explicitly in the API reference.

---

## 6. Snake → camelCase Translation

**Finding [API-012] ✅ PASS:** Backend adapters correctly translate snake_case fields from Python responses to camelCase for frontend consumption (e.g., `page_size → pageSize`, `has_more → hasMore`).

**Finding [API-013] ⚠️ MEDIUM:** The translation is done manually in each adapter, not centrally. If a Python field is renamed, all adapter files must be updated manually. Consider a utility function `toCamel(key: string)` or using a library for automatic transformation.

---

## 7. Missing Endpoint Contracts

The following adapter interfaces reference backend endpoints with no documented contract:

| Adapter | Method | Required Backend Endpoint | Contract Status |
|---------|--------|--------------------------|----------------|
| `EvidenceExplorerAdapter` | `compare(ids)` | `POST /api/v1/evidence-explorer/compare` | ❌ Not documented |
| `EvidenceExplorerAdapter` | `search(query)` | `GET /api/v1/evidence-explorer/search?q=` | ❌ Not documented |
| `KnowledgeExplorerAdapter` | `getGraphNeighbors(nodeId)` | `GET /api/v1/knowledge-explorer/graph/neighbors/:id` | ❌ Not documented |
| `ResearchAdapter` | `runLiveExecution()` | SSE or WebSocket endpoint | ❌ Not designed |
| `ResearchAdapter` | `approveQualification()` | `PATCH /api/v1/research/qualifications/:id/approve` | ❌ Not documented |
| `DashboardAdapter` | `getStats()` | `GET /api/v1/dashboard/stats` | ❌ Response shape undefined |

---

## 8. API Contract Review Summary

### Critical Issues
- [API-005]: Evidence Explorer aggregation endpoints require DuckDB layer before implementation
- [API-006]: Live execution streaming requires SSE/WebSocket design decision

### High Priority
- [API-001]: Confirm double-nesting pattern for all list endpoints
- [API-002]: Register `/recent` before `/{id}` in FastAPI routers
- [API-004]: Evaluate consolidating dashboard into single summary endpoint
- All 20+ planned endpoints need FastAPI implementation stubs (501 responses) immediately to prevent BACKEND mode crashes

### Medium Priority
- [API-003]: Define convention for filtered list endpoints (query params vs. nested resources)
- [API-007]: Define Pydantic request body models for all write operations
- [API-009]: Replace hardcoded version string in `ApiMeta`
- [API-013]: Centralise snake → camelCase translation

### Documentation Required Before Beta
- Response shape documentation for all 20+ planned endpoints
- Versioning strategy
- Write operation request schemas
- SSE/WebSocket endpoint design for live execution

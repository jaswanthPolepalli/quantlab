# QuantLab Studio – Integration Layer (EPIC 4)

## Overview

EPIC 4 replaces the monolithic mock-service imports with a production-ready API
abstraction layer. No UI component was changed; the data pipeline was cleanly
severed at the hook / service boundary.

---

## Architecture

```
Component
  └── TanStack Query hook  (src/lib/hooks/)
        └── Domain API fn  (src/lib/api/{experiments,evidence,…}.ts)
              └── Adapter  (src/lib/api/adapters/{mock,backend}/)
                    └── Mock service  OR  HTTP ApiClient
```

No component ever imports from `@/lib/mock/*` or `@/lib/api/adapters/*` directly.

---

## Data Source Switching

Set `NEXT_PUBLIC_DATA_SOURCE` in your `.env`:

| Value     | Behaviour                                              |
|-----------|--------------------------------------------------------|
| `MOCK`    | (default) Always use mock adapters – no network calls  |
| `BACKEND` | Always use the real Python HTTP backend                |
| `AUTO`    | Health-probe backend; fall back to MOCK on failure     |

The UI **cannot** know which source is active.

---

## New Files

### `src/lib/api/`
| File | Purpose |
|------|---------|
| `types.ts` | Shared request/response types, auth placeholder, feature flags |
| `errors.ts` | `QuantLabApiError`, `normaliseError`, `codeFromStatus`, `errorFromResponse` |
| `client.ts` | `ApiClient` – typed fetch with retry, timeout, auth header injection |
| `logger.ts` | Structured request logger + `TimingStore` for debug panel |
| `env.ts` | `getDataSourceMode()` – resolves the env var |
| `index.ts` | Public barrel export |
| `experiments.ts` | Domain-level experiment functions |
| `evidence.ts` | Domain-level evidence functions |
| `knowledge.ts` | Domain-level knowledge functions |
| `validation.ts` | Domain-level validation functions |
| `datasets.ts` | Domain-level dataset functions |
| `reports.ts` | Domain-level report functions |

### `src/lib/api/adapters/`
| File | Purpose |
|------|---------|
| `types.ts` | Adapter interface contracts (every adapter must implement these) |
| `index.ts` | Adapter registry – resolves mode and returns the right adapter module |
| `mock/` | Thin wrappers over the existing mock service layer |
| `backend/` | Real HTTP adapters backed by `ApiClient` |

### `src/lib/hooks/`
| File | Purpose |
|------|---------|
| `useExperiments.ts` | TanStack Query hooks for experiments |
| `useDashboard.ts` | TanStack Query hooks for all dashboard widgets |
| `useNotifications.ts` | TanStack Query hook for notifications |

### `src/components/`
| File | Purpose |
|------|---------|
| `debug/DebugPanel.tsx` | Dev-only panel (Shift+D) showing request log, timing, mode badge |
| `ui/ApiErrorBoundary.tsx` | Class error boundary + `ApiErrorCard` for polished error states |

---

## Backend Contracts

The `src/lib/api/adapters/backend/` files document the expected Python API
endpoints inline via JSDoc comments.  Key patterns:

| Domain | Base path |
|--------|-----------|
| Experiments | `/api/v1/experiments` |
| Evidence | `/api/v1/evidence` |
| Knowledge | `/api/v1/knowledge` |
| Validation | `/api/v1/validations` |
| Datasets | `/api/v1/datasets` |
| Reports | `/api/v1/reports` |
| Dashboard | `/api/v1/dashboard/{stats,research-progress,…}` |
| Evidence Explorer | `/api/v1/evidence-explorer/{list,/:id,/graph,…}` |
| Knowledge Explorer | `/api/v1/knowledge-explorer/{knowledge,/hypotheses,…}` |
| Research Journey | `/api/v1/research/{hypotheses,experiment-configs,…}` |
| Notifications | `/api/v1/notifications` |

Python responses should be snake_case (e.g. `page_size`, `has_more`); adapters
translate to camelCase on the way in.

---

## Error Handling

All errors are normalised to `QuantLabApiError` before reaching the UI:

| Code | Trigger |
|------|---------|
| `OFFLINE` | `navigator.onLine === false` |
| `TIMEOUT` | `AbortError` from fetch timeout |
| `NETWORK_ERROR` | Fetch failure |
| `UNAUTHORIZED` | HTTP 401 |
| `FORBIDDEN` | HTTP 403 |
| `NOT_FOUND` | HTTP 404 |
| `VALIDATION_ERROR` | HTTP 422 |
| `SERVER_ERROR` | HTTP 5xx |
| `EMPTY_RESPONSE` | Null/undefined body on 2xx |
| `PARSE_ERROR` | JSON parse failure |
| `UNKNOWN` | Everything else |

`QuantLabApiError.isRetryable` gates the client-side retry loop.

---

## Auth Placeholder

`src/lib/api/types.ts` defines `AuthContext` and `AuthProvider`.  The
`ApiClient` accepts an optional `authProvider` in its config and injects
`Authorization: Bearer …` or `X-API-Key: …` headers automatically.
No authentication is implemented; the interfaces are wired and ready.

---

## Observability (Dev)

- Every request gets a unique `X-Request-ID` header
- `timingStore` (in `src/lib/api/logger.ts`) retains the last 200 request timings
- `DebugPanel` component (`Shift+D`) renders timings, status codes, duration, mode badge
- All logging is a no-op in production (`NODE_ENV !== "development"`)

---

## Tests Added

| File | Coverage |
|------|---------|
| `src/test/errors.test.ts` | `QuantLabApiError`, `normaliseError`, `codeFromStatus`, `errorFromResponse` |
| `src/test/env.test.ts` | `getDataSourceMode`, `setDataSourceMode`, `isLiveBackend` |
| `src/test/api-client.test.ts` | `ApiClient` – GET/POST/PATCH/DELETE, params, retry policy, error mapping |
| `src/test/adapter-mock.test.ts` | Every mock adapter (experiments → research) wiring |
| `src/test/api-integration.test.ts` | Full stack: env → adapter → domain function → response |

Existing tests (`mock-services.test.ts`, `evidence-explorer.test.ts`,
`knowledge-explorer.test.ts`, `research-journey.test.ts`, `utils.test.ts`)
remain unchanged and continue to pass.

---

## How to Develop Against the Real Backend

1. Start the Python backend: `uvicorn quantlab_api.main:app --reload`
2. Set in `.env.local`:
   ```env
   NEXT_PUBLIC_DATA_SOURCE=BACKEND
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```
3. Run the studio: `pnpm dev`

Switch back to mocks instantly by removing / changing `NEXT_PUBLIC_DATA_SOURCE`.

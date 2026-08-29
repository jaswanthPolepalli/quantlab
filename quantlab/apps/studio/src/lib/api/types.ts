/**
 * QuantLab API Layer – Shared Types
 *
 * Canonical request/response shapes shared by all adapters and the API client.
 * These types match the Python backend contract and are the single source of truth
 * for what the integration layer speaks.
 */

// ── Pagination ────────────────────────────────────────────────────────────────

export interface PaginationParams {
  page?: number;
  pageSize?: number;
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  pageSize: number;
  hasMore: boolean;
}

// ── HTTP primitives ───────────────────────────────────────────────────────────

export type HttpMethod = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";

export interface RequestConfig {
  method: HttpMethod;
  path: string;
  params?: Record<string, string | number | boolean | undefined>;
  body?: unknown;
  signal?: AbortSignal;
  /** Override global timeout (ms) */
  timeout?: number;
}

export interface ResponseMetadata {
  status: number;
  durationMs: number;
  requestId: string;
}

export interface ApiResponse<T> {
  data: T;
  meta: ResponseMetadata;
}

// ── Error codes ────────────────────────────────────────────────────────────────

export type ApiErrorCode =
  | "NETWORK_ERROR"
  | "TIMEOUT"
  | "OFFLINE"
  | "UNAUTHORIZED"
  | "FORBIDDEN"
  | "NOT_FOUND"
  | "VALIDATION_ERROR"
  | "SERVER_ERROR"
  | "EMPTY_RESPONSE"
  | "PARSE_ERROR"
  | "UNKNOWN";

export interface ApiError {
  code: ApiErrorCode;
  message: string;
  status?: number;
  details?: Record<string, unknown>;
  /** Original Error instance */
  cause?: unknown;
}

// ── Feature Flags ─────────────────────────────────────────────────────────────

export interface FeatureFlags {
  enableDebugPanel: boolean;
  enablePerformanceMetrics: boolean;
  enableRequestLogging: boolean;
  enableRetry: boolean;
}

// ── Auth Placeholder ──────────────────────────────────────────────────────────
// Not implemented — interfaces only, ready for future auth integration.

export type AuthScheme = "bearer" | "api_key" | "none";

export interface AuthContext {
  scheme: AuthScheme;
  /** Bearer token or API key value — undefined when scheme === "none" */
  credential?: string;
  /** Subject identifier (user ID, service account, etc.) */
  subject?: string;
  /** Expiry epoch ms — undefined when auth is not time-bounded */
  expiresAt?: number;
}

export interface AuthProvider {
  /** Returns a fresh AuthContext before each request */
  getAuthContext(): Promise<AuthContext>;
  /** Called when a 401 response is received; should refresh credentials */
  onUnauthorized(): Promise<void>;
}

// ── Data-source mode ──────────────────────────────────────────────────────────

export type DataSourceMode = "MOCK" | "BACKEND" | "AUTO";

// ── Observability ─────────────────────────────────────────────────────────────

export interface RequestTiming {
  requestId: string;
  endpoint: string;
  method: HttpMethod;
  startedAt: number; // Date.now()
  completedAt: number;
  durationMs: number;
  status: number | "timeout" | "network_error";
  cached: boolean;
}

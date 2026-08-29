// ─── QuantLab Shared Type Definitions ─────────────────────────────────────────
// These types are shared across frontend apps and backend services.
// No business logic is implemented here – types only.

// ── API Response Envelope ─────────────────────────────────────────────────────

export interface ApiResponse<T = unknown> {
  success: boolean;
  data?: T;
  error?: ApiError;
  meta?: ApiMeta;
}

export interface ApiError {
  code: string;
  message: string;
  details?: Record<string, unknown>;
}

export interface ApiMeta {
  timestamp: string;
  requestId: string;
  version: string;
}

// ── Pagination ────────────────────────────────────────────────────────────────

export interface PaginationParams {
  page: number;
  pageSize: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

// ── Health Check ──────────────────────────────────────────────────────────────

export interface HealthCheckResponse {
  status: "ok" | "degraded" | "unhealthy";
  version: string;
  timestamp: string;
  services: Record<string, ServiceHealth>;
}

export interface ServiceHealth {
  status: "ok" | "degraded" | "unhealthy";
  latencyMs?: number;
  message?: string;
}

// ── Environment ───────────────────────────────────────────────────────────────

export type Environment = "development" | "staging" | "production";

export type LogLevel = "debug" | "info" | "warn" | "error";

// ── Utility Types ─────────────────────────────────────────────────────────────

/** Make specific keys of T required */
export type WithRequired<T, K extends keyof T> = T & { [P in K]-?: T[P] };

/** Make specific keys of T optional */
export type WithOptional<T, K extends keyof T> = Omit<T, K> & Partial<Pick<T, K>>;

/** Readonly deep type */
export type DeepReadonly<T> = {
  readonly [P in keyof T]: T[P] extends object ? DeepReadonly<T[P]> : T[P];
};

/** Extract the resolved type of a Promise */
export type Awaited<T> = T extends Promise<infer U> ? Awaited<U> : T;

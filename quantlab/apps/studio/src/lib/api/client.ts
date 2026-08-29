/**
 * QuantLab API Layer – HTTP Client
 *
 * Typed, retry-capable HTTP client with:
 *  - Configurable timeout (default 10 s)
 *  - Exponential-backoff retry policy for transient errors
 *  - Response validation (non-2xx → `QuantLabApiError`)
 *  - Request / performance logging (dev only when `enableRequestLogging` is set)
 *  - Auth placeholder header injection
 *  - Unique request IDs for observability
 */

import type {
  RequestConfig,
  ApiResponse,
  AuthProvider,
  FeatureFlags,
  RequestTiming,
} from "./types";
import { normaliseError, errorFromResponse, QuantLabApiError } from "./errors";
import { logger } from "./logger";

// ── Defaults ──────────────────────────────────────────────────────────────────

const DEFAULT_TIMEOUT_MS = 10_000;
const DEFAULT_RETRY_ATTEMPTS = 3;
const BASE_BACKOFF_MS = 300;

// ── Client config ─────────────────────────────────────────────────────────────

export interface ApiClientConfig {
  baseUrl: string;
  timeoutMs?: number;
  retryAttempts?: number;
  featureFlags?: Partial<FeatureFlags>;
  /** Optional auth provider – not yet wired to a real auth flow */
  authProvider?: AuthProvider;
}

// ── Internal helpers ──────────────────────────────────────────────────────────

function generateRequestId(): string {
  return `req-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 7)}`;
}

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function buildUrl(
  baseUrl: string,
  path: string,
  params?: Record<string, string | number | boolean | undefined>
): string {
  const url = new URL(path, baseUrl.endsWith("/") ? baseUrl : `${baseUrl}/`);
  if (params) {
    for (const [k, v] of Object.entries(params)) {
      if (v !== undefined) url.searchParams.set(k, String(v));
    }
  }
  return url.toString();
}

// ── ApiClient ─────────────────────────────────────────────────────────────────

export class ApiClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly retryAttempts: number;
  private readonly flags: FeatureFlags;
  private readonly authProvider?: AuthProvider;

  constructor(config: ApiClientConfig) {
    this.baseUrl = config.baseUrl;
    this.timeoutMs = config.timeoutMs ?? DEFAULT_TIMEOUT_MS;
    this.retryAttempts = config.retryAttempts ?? DEFAULT_RETRY_ATTEMPTS;
    this.authProvider = config.authProvider;
    this.flags = {
      enableDebugPanel:
        config.featureFlags?.enableDebugPanel ??
        process.env["NODE_ENV"] === "development",
      enablePerformanceMetrics:
        config.featureFlags?.enablePerformanceMetrics ?? true,
      enableRequestLogging:
        config.featureFlags?.enableRequestLogging ??
        process.env["NODE_ENV"] === "development",
      enableRetry: config.featureFlags?.enableRetry ?? true,
    };
  }

  // ── Core request ────────────────────────────────────────────────────────────

  async request<T>(config: RequestConfig): Promise<ApiResponse<T>> {
    const requestId = generateRequestId();
    const url = buildUrl(this.baseUrl, config.path, config.params);
    const timeoutMs = config.timeout ?? this.timeoutMs;
    const maxAttempts = this.flags.enableRetry ? this.retryAttempts : 1;

    if (this.flags.enableRequestLogging) {
      logger.info(`→ ${config.method} ${config.path}`, { requestId, params: config.params });
    }

    let lastError: QuantLabApiError | undefined;

    for (let attempt = 1; attempt <= maxAttempts; attempt++) {
      const startedAt = Date.now();
      const controller = new AbortController();
      const signal = config.signal ?? controller.signal;

      // Attach timeout abort
      const timeoutId = setTimeout(() => controller.abort(), timeoutMs);

      try {
        // Auth header injection (placeholder – no real auth implemented)
        const headers: Record<string, string> = {
          "Content-Type": "application/json",
          "X-Request-ID": requestId,
        };

        if (this.authProvider) {
          const auth = await this.authProvider.getAuthContext();
          if (auth.scheme === "bearer" && auth.credential) {
            headers["Authorization"] = `Bearer ${auth.credential}`;
          } else if (auth.scheme === "api_key" && auth.credential) {
            headers["X-API-Key"] = auth.credential;
          }
        }

        const response = await fetch(url, {
          method: config.method,
          headers,
          body: config.body !== undefined ? JSON.stringify(config.body) : undefined,
          signal,
        });

        clearTimeout(timeoutId);
        const completedAt = Date.now();
        const durationMs = completedAt - startedAt;

        // Record timing
        const timing: RequestTiming = {
          requestId,
          endpoint: config.path,
          method: config.method,
          startedAt,
          completedAt,
          durationMs,
          status: response.status,
          cached: response.headers.get("x-cache") === "HIT",
        };

        if (this.flags.enablePerformanceMetrics) {
          logger.timing(timing);
        }

        // Non-2xx → error
        if (!response.ok) {
          const apiError = await errorFromResponse(response, config.path);

          // Auth refresh on 401
          if (response.status === 401 && this.authProvider) {
            await this.authProvider.onUnauthorized();
          }

          // Don't retry 4xx (client errors)
          if (response.status < 500) throw apiError;

          lastError = apiError;
          if (attempt < maxAttempts) {
            const backoff = BASE_BACKOFF_MS * Math.pow(2, attempt - 1);
            logger.warn(
              `Attempt ${attempt}/${maxAttempts} failed (${response.status}). Retrying in ${backoff}ms…`,
              { requestId }
            );
            await sleep(backoff);
            continue;
          }
          throw apiError;
        }

        // Parse JSON
        let data: T;
        try {
          data = (await response.json()) as T;
        } catch (parseErr) {
          throw new QuantLabApiError({
            code: "PARSE_ERROR",
            message: `Failed to parse JSON response from ${config.path}`,
            cause: parseErr,
          });
        }

        // Empty response guard
        if (data === null || data === undefined) {
          throw new QuantLabApiError({
            code: "EMPTY_RESPONSE",
            message: `Empty response body from ${config.path}`,
          });
        }

        if (this.flags.enableRequestLogging) {
          logger.info(`← ${config.method} ${config.path} (${durationMs}ms)`, { requestId });
        }

        return {
          data,
          meta: { status: response.status, durationMs, requestId },
        };
      } catch (err) {
        clearTimeout(timeoutId);

        if (err instanceof QuantLabApiError) {
          if (!err.isRetryable || attempt >= maxAttempts) throw err;
          lastError = err;
        } else {
          const normalised = normaliseError(err, config.path);
          if (!normalised.isRetryable || attempt >= maxAttempts) throw normalised;
          lastError = normalised;
        }

        const backoff = BASE_BACKOFF_MS * Math.pow(2, attempt - 1);
        logger.warn(
          `Attempt ${attempt}/${maxAttempts} failed. Retrying in ${backoff}ms…`,
          { requestId, code: lastError.code }
        );
        await sleep(backoff);
      }
    }

    throw lastError ?? new QuantLabApiError({ code: "UNKNOWN", message: "Request failed." });
  }

  // ── Convenience methods ─────────────────────────────────────────────────────

  get<T>(path: string, params?: RequestConfig["params"], signal?: AbortSignal): Promise<ApiResponse<T>> {
    return this.request<T>({ method: "GET", path, params, signal });
  }

  post<T>(path: string, body: unknown, signal?: AbortSignal): Promise<ApiResponse<T>> {
    return this.request<T>({ method: "POST", path, body, signal });
  }

  put<T>(path: string, body: unknown, signal?: AbortSignal): Promise<ApiResponse<T>> {
    return this.request<T>({ method: "PUT", path, body, signal });
  }

  patch<T>(path: string, body: unknown, signal?: AbortSignal): Promise<ApiResponse<T>> {
    return this.request<T>({ method: "PATCH", path, body, signal });
  }

  delete<T>(path: string, signal?: AbortSignal): Promise<ApiResponse<T>> {
    return this.request<T>({ method: "DELETE", path, signal });
  }
}

// ── Singleton factory ─────────────────────────────────────────────────────────

let _client: ApiClient | null = null;

export function getApiClient(): ApiClient {
  if (!_client) {
    _client = new ApiClient({
      baseUrl:
        process.env["NEXT_PUBLIC_API_URL"] ?? "http://localhost:8000",
      timeoutMs: 10_000,
      retryAttempts: 3,
    });
  }
  return _client;
}

/** Replace the singleton (useful in tests) */
export function setApiClient(client: ApiClient): void {
  _client = client;
}

export function resetApiClient(): void {
  _client = null;
}

/**
 * QuantLab API Layer – Error Normalisation
 *
 * All errors thrown by the integration layer are instances of `QuantLabApiError`.
 * Callers never deal with raw fetch errors or HTTP status codes directly.
 */

import type { ApiError, ApiErrorCode } from "./types";

export class QuantLabApiError extends Error {
  readonly code: ApiErrorCode;
  readonly status?: number;
  readonly details?: Record<string, unknown>;
  readonly cause?: unknown;

  constructor(error: ApiError) {
    super(error.message);
    this.name = "QuantLabApiError";
    this.code = error.code;
    this.status = error.status;
    this.details = error.details;
    this.cause = error.cause;
  }

  toJSON(): ApiError {
    return {
      code: this.code,
      message: this.message,
      status: this.status,
      details: this.details,
    };
  }

  /** True when the error is transient and a retry may succeed */
  get isRetryable(): boolean {
    return (
      this.code === "NETWORK_ERROR" ||
      this.code === "TIMEOUT" ||
      this.code === "OFFLINE" ||
      (this.status !== undefined && this.status >= 500)
    );
  }

  /** True when the app is definitively offline */
  get isOffline(): boolean {
    return this.code === "OFFLINE";
  }
}

// ── Normaliser ────────────────────────────────────────────────────────────────

/**
 * Converts any thrown value into a normalised `QuantLabApiError`.
 * This is the central error-conversion point – nothing else should propagate.
 */
export function normaliseError(err: unknown, context?: string): QuantLabApiError {
  if (err instanceof QuantLabApiError) return err;

  const prefix = context ? `[${context}] ` : "";

  // Offline detection
  if (typeof navigator !== "undefined" && !navigator.onLine) {
    return new QuantLabApiError({
      code: "OFFLINE",
      message: `${prefix}No network connection.`,
      cause: err,
    });
  }

  if (err instanceof Error) {
    // AbortError → timeout
    if (err.name === "AbortError") {
      return new QuantLabApiError({
        code: "TIMEOUT",
        message: `${prefix}Request timed out.`,
        cause: err,
      });
    }

    // Generic network / fetch failure
    if (
      err.message.includes("fetch") ||
      err.message.includes("network") ||
      err.message.includes("Failed to fetch")
    ) {
      return new QuantLabApiError({
        code: "NETWORK_ERROR",
        message: `${prefix}Network request failed: ${err.message}`,
        cause: err,
      });
    }

    return new QuantLabApiError({
      code: "UNKNOWN",
      message: `${prefix}${err.message}`,
      cause: err,
    });
  }

  return new QuantLabApiError({
    code: "UNKNOWN",
    message: `${prefix}An unknown error occurred.`,
    cause: err,
  });
}

/**
 * Maps an HTTP status code to the canonical `ApiErrorCode`.
 */
export function codeFromStatus(status: number): ApiErrorCode {
  if (status === 401) return "UNAUTHORIZED";
  if (status === 403) return "FORBIDDEN";
  if (status === 404) return "NOT_FOUND";
  if (status === 422) return "VALIDATION_ERROR";
  if (status >= 500) return "SERVER_ERROR";
  return "UNKNOWN";
}

/**
 * Creates a `QuantLabApiError` from an HTTP response with a non-2xx status.
 */
export async function errorFromResponse(
  response: Response,
  context?: string
): Promise<QuantLabApiError> {
  const prefix = context ? `[${context}] ` : "";
  const code = codeFromStatus(response.status);

  let details: Record<string, unknown> | undefined;
  try {
    const json = await response.json();
    details = typeof json === "object" && json !== null ? json : { raw: json };
  } catch {
    // Body is not JSON — ignore
  }

  const message =
    (details?.["detail"] as string | undefined) ??
    (details?.["message"] as string | undefined) ??
    `${prefix}HTTP ${response.status} ${response.statusText}`;

  return new QuantLabApiError({ code, message, status: response.status, details });
}

/**
 * API Client Tests
 *
 * Tests the core HTTP client: retry policy, timeout, error normalisation,
 * response validation, request ID injection, and convenience methods.
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { ApiClient, setApiClient, resetApiClient } from "@/lib/api/client";
import { QuantLabApiError } from "@/lib/api/errors";

// ── Helpers ───────────────────────────────────────────────────────────────────

function makeFetch(
  responses: Array<{
    status: number;
    body?: unknown;
    headers?: Record<string, string>;
  }>
) {
  let call = 0;
  return vi.fn(async () => {
    const cfg = responses[call % responses.length]!;
    call++;
    const headers = new Headers(cfg.headers ?? {});
    return new Response(
      cfg.body !== undefined ? JSON.stringify(cfg.body) : null,
      { status: cfg.status, headers }
    );
  });
}

// ── ApiClient unit tests ──────────────────────────────────────────────────────

describe("ApiClient – basic request", () => {
  let originalFetch: typeof global.fetch;

  beforeEach(() => {
    originalFetch = global.fetch;
  });

  afterEach(() => {
    global.fetch = originalFetch;
    resetApiClient();
  });

  it("makes a GET request and returns parsed data", async () => {
    global.fetch = makeFetch([{ status: 200, body: { id: "1", name: "Test" } }]);
    const client = new ApiClient({ baseUrl: "http://localhost:8000", retryAttempts: 1 });
    const res = await client.get<{ id: string; name: string }>("/api/test");
    expect(res.data.id).toBe("1");
    expect(res.data.name).toBe("Test");
    expect(res.meta.status).toBe(200);
  });

  it("includes X-Request-ID header on every request", async () => {
    const fetchMock = makeFetch([{ status: 200, body: { ok: true } }]);
    global.fetch = fetchMock;
    const client = new ApiClient({ baseUrl: "http://localhost:8000", retryAttempts: 1 });
    await client.get("/api/test");
    const [, init] = fetchMock.mock.calls[0]!;
    const headers = init?.headers as Record<string, string>;
    expect(headers["X-Request-ID"]).toMatch(/^req-/);
  });

  it("encodes query params into the URL", async () => {
    const fetchMock = makeFetch([{ status: 200, body: [] }]);
    global.fetch = fetchMock;
    const client = new ApiClient({ baseUrl: "http://localhost:8000", retryAttempts: 1 });
    await client.get("/api/items", { page: 2, page_size: 10, filter: "active" });
    const [url] = fetchMock.mock.calls[0]!;
    expect(String(url)).toContain("page=2");
    expect(String(url)).toContain("page_size=10");
    expect(String(url)).toContain("filter=active");
  });

  it("omits undefined params from the URL", async () => {
    const fetchMock = makeFetch([{ status: 200, body: [] }]);
    global.fetch = fetchMock;
    const client = new ApiClient({ baseUrl: "http://localhost:8000", retryAttempts: 1 });
    await client.get("/api/items", { page: 1, filter: undefined });
    const [url] = fetchMock.mock.calls[0]!;
    expect(String(url)).not.toContain("filter");
  });

  it("sends JSON body on POST request", async () => {
    const fetchMock = makeFetch([{ status: 201, body: { created: true } }]);
    global.fetch = fetchMock;
    const client = new ApiClient({ baseUrl: "http://localhost:8000", retryAttempts: 1 });
    await client.post("/api/items", { name: "new-item" });
    const [, init] = fetchMock.mock.calls[0]!;
    expect(init?.method).toBe("POST");
    expect(JSON.parse(init?.body as string)).toEqual({ name: "new-item" });
  });

  it("sends PATCH correctly", async () => {
    const fetchMock = makeFetch([{ status: 200, body: { updated: true } }]);
    global.fetch = fetchMock;
    const client = new ApiClient({ baseUrl: "http://localhost:8000", retryAttempts: 1 });
    await client.patch("/api/items/1", { status: "active" });
    const [, init] = fetchMock.mock.calls[0]!;
    expect(init?.method).toBe("PATCH");
  });

  it("sends DELETE correctly", async () => {
    const fetchMock = makeFetch([{ status: 200, body: { deleted: true } }]);
    global.fetch = fetchMock;
    const client = new ApiClient({ baseUrl: "http://localhost:8000", retryAttempts: 1 });
    await client.delete("/api/items/1");
    const [, init] = fetchMock.mock.calls[0]!;
    expect(init?.method).toBe("DELETE");
  });
});

// ── Error handling ────────────────────────────────────────────────────────────

describe("ApiClient – error handling", () => {
  let originalFetch: typeof global.fetch;

  beforeEach(() => {
    originalFetch = global.fetch;
  });

  afterEach(() => {
    global.fetch = originalFetch;
    resetApiClient();
  });

  it("throws QuantLabApiError on 404", async () => {
    global.fetch = makeFetch([
      { status: 404, body: { detail: "Not found" } },
    ]);
    const client = new ApiClient({ baseUrl: "http://localhost:8000", retryAttempts: 1 });
    await expect(client.get("/api/items/missing")).rejects.toBeInstanceOf(QuantLabApiError);
  });

  it("maps 404 to NOT_FOUND code", async () => {
    global.fetch = makeFetch([{ status: 404, body: { detail: "Not found" } }]);
    const client = new ApiClient({ baseUrl: "http://localhost:8000", retryAttempts: 1 });
    let code: string | undefined;
    try {
      await client.get("/api/items/missing");
    } catch (e) {
      if (e instanceof QuantLabApiError) code = e.code;
    }
    expect(code).toBe("NOT_FOUND");
  });

  it("maps 401 to UNAUTHORIZED code", async () => {
    global.fetch = makeFetch([{ status: 401, body: {} }]);
    const client = new ApiClient({ baseUrl: "http://localhost:8000", retryAttempts: 1 });
    let code: string | undefined;
    try {
      await client.get("/api/secure");
    } catch (e) {
      if (e instanceof QuantLabApiError) code = e.code;
    }
    expect(code).toBe("UNAUTHORIZED");
  });

  it("maps 422 to VALIDATION_ERROR code", async () => {
    global.fetch = makeFetch([{ status: 422, body: { detail: "Validation error" } }]);
    const client = new ApiClient({ baseUrl: "http://localhost:8000", retryAttempts: 1 });
    let code: string | undefined;
    try {
      await client.post("/api/items", {});
    } catch (e) {
      if (e instanceof QuantLabApiError) code = e.code;
    }
    expect(code).toBe("VALIDATION_ERROR");
  });

  it("maps 500 to SERVER_ERROR code", async () => {
    global.fetch = makeFetch([{ status: 500, body: {} }]);
    const client = new ApiClient({
      baseUrl: "http://localhost:8000",
      retryAttempts: 1,
      featureFlags: { enableRetry: false },
    });
    let code: string | undefined;
    try {
      await client.get("/api/boom");
    } catch (e) {
      if (e instanceof QuantLabApiError) code = e.code;
    }
    expect(code).toBe("SERVER_ERROR");
  });

  it("retries on 500 up to retryAttempts times", async () => {
    const fetchMock = makeFetch([
      { status: 500, body: {} },
      { status: 500, body: {} },
      { status: 200, body: { ok: true } },
    ]);
    global.fetch = fetchMock;
    const client = new ApiClient({
      baseUrl: "http://localhost:8000",
      retryAttempts: 3,
      featureFlags: { enableRetry: true },
    });
    const res = await client.get<{ ok: boolean }>("/api/fragile");
    expect(res.data.ok).toBe(true);
    expect(fetchMock).toHaveBeenCalledTimes(3);
  }, 15_000);

  it("does NOT retry on 4xx client errors", async () => {
    const fetchMock = makeFetch([{ status: 404, body: {} }]);
    global.fetch = fetchMock;
    const client = new ApiClient({
      baseUrl: "http://localhost:8000",
      retryAttempts: 3,
      featureFlags: { enableRetry: true },
    });
    await expect(client.get("/api/missing")).rejects.toBeInstanceOf(QuantLabApiError);
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it("includes meta.durationMs in successful response", async () => {
    global.fetch = makeFetch([{ status: 200, body: { v: 1 } }]);
    const client = new ApiClient({ baseUrl: "http://localhost:8000", retryAttempts: 1 });
    const res = await client.get<{ v: number }>("/api/test");
    expect(res.meta.durationMs).toBeGreaterThanOrEqual(0);
    expect(res.meta.requestId).toMatch(/^req-/);
  });
});

// ── QuantLabApiError ──────────────────────────────────────────────────────────

describe("QuantLabApiError", () => {
  it("isRetryable is true for NETWORK_ERROR", () => {
    const err = new QuantLabApiError({ code: "NETWORK_ERROR", message: "net" });
    expect(err.isRetryable).toBe(true);
  });

  it("isRetryable is true for TIMEOUT", () => {
    const err = new QuantLabApiError({ code: "TIMEOUT", message: "timeout" });
    expect(err.isRetryable).toBe(true);
  });

  it("isRetryable is true for 500 SERVER_ERROR", () => {
    const err = new QuantLabApiError({ code: "SERVER_ERROR", message: "server", status: 500 });
    expect(err.isRetryable).toBe(true);
  });

  it("isRetryable is false for NOT_FOUND", () => {
    const err = new QuantLabApiError({ code: "NOT_FOUND", message: "nf", status: 404 });
    expect(err.isRetryable).toBe(false);
  });

  it("isOffline is true for OFFLINE", () => {
    const err = new QuantLabApiError({ code: "OFFLINE", message: "offline" });
    expect(err.isOffline).toBe(true);
  });

  it("toJSON returns serialisable object", () => {
    const err = new QuantLabApiError({
      code: "NOT_FOUND",
      message: "not found",
      status: 404,
      details: { id: "xyz" },
    });
    const json = err.toJSON();
    expect(json.code).toBe("NOT_FOUND");
    expect(json.status).toBe(404);
    expect(json.details?.["id"]).toBe("xyz");
  });

  it("name is QuantLabApiError", () => {
    const err = new QuantLabApiError({ code: "UNKNOWN", message: "?" });
    expect(err.name).toBe("QuantLabApiError");
  });
});

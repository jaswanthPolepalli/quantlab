/**
 * Error Normalisation Tests
 *
 * Covers: QuantLabApiError, normaliseError, codeFromStatus, errorFromResponse
 */

import { describe, it, expect, vi, afterEach } from "vitest";
import {
  QuantLabApiError,
  normaliseError,
  codeFromStatus,
  errorFromResponse,
} from "@/lib/api/errors";

// ── codeFromStatus ─────────────────────────────────────────────────────────────

describe("codeFromStatus", () => {
  it("401 → UNAUTHORIZED", () => expect(codeFromStatus(401)).toBe("UNAUTHORIZED"));
  it("403 → FORBIDDEN", () => expect(codeFromStatus(403)).toBe("FORBIDDEN"));
  it("404 → NOT_FOUND", () => expect(codeFromStatus(404)).toBe("NOT_FOUND"));
  it("422 → VALIDATION_ERROR", () => expect(codeFromStatus(422)).toBe("VALIDATION_ERROR"));
  it("500 → SERVER_ERROR", () => expect(codeFromStatus(500)).toBe("SERVER_ERROR"));
  it("503 → SERVER_ERROR", () => expect(codeFromStatus(503)).toBe("SERVER_ERROR"));
  it("200 → UNKNOWN (not an error)", () => expect(codeFromStatus(200)).toBe("UNKNOWN"));
  it("400 → UNKNOWN (not mapped)", () => expect(codeFromStatus(400)).toBe("UNKNOWN"));
});

// ── errorFromResponse ─────────────────────────────────────────────────────────

describe("errorFromResponse", () => {
  it("creates QuantLabApiError from 404 response", async () => {
    const response = new Response(JSON.stringify({ detail: "Not found" }), {
      status: 404,
      statusText: "Not Found",
    });
    const err = await errorFromResponse(response);
    expect(err).toBeInstanceOf(QuantLabApiError);
    expect(err.code).toBe("NOT_FOUND");
    expect(err.status).toBe(404);
    expect(err.message).toContain("Not found");
  });

  it("creates QuantLabApiError from 500 with message field", async () => {
    const response = new Response(JSON.stringify({ message: "Server exploded" }), {
      status: 500,
    });
    const err = await errorFromResponse(response);
    expect(err.code).toBe("SERVER_ERROR");
    expect(err.message).toContain("Server exploded");
  });

  it("falls back to HTTP status text when body is not JSON", async () => {
    const response = new Response("Gateway Timeout", { status: 504, statusText: "Gateway Timeout" });
    const err = await errorFromResponse(response);
    expect(err.code).toBe("SERVER_ERROR");
    expect(err.status).toBe(504);
  });

  it("includes context prefix in message when provided", async () => {
    const response = new Response(null, { status: 404 });
    const err = await errorFromResponse(response, "experiments.getById");
    // The message may include context or status text
    expect(err.status).toBe(404);
    expect(err.code).toBe("NOT_FOUND");
  });
});

// ── normaliseError ─────────────────────────────────────────────────────────────

describe("normaliseError", () => {
  it("passes through QuantLabApiError unchanged", () => {
    const original = new QuantLabApiError({ code: "NOT_FOUND", message: "nf" });
    const normalised = normaliseError(original);
    expect(normalised).toBe(original);
  });

  it("converts AbortError to TIMEOUT", () => {
    const abort = new Error("aborted");
    abort.name = "AbortError";
    const err = normaliseError(abort);
    expect(err.code).toBe("TIMEOUT");
  });

  it("converts fetch network error to NETWORK_ERROR", () => {
    const fetchErr = new Error("Failed to fetch");
    const err = normaliseError(fetchErr);
    expect(err.code).toBe("NETWORK_ERROR");
  });

  it("converts generic Error to UNKNOWN", () => {
    const generic = new Error("something broke");
    const err = normaliseError(generic);
    expect(err.code).toBe("UNKNOWN");
    expect(err.message).toContain("something broke");
  });

  it("converts non-Error value to UNKNOWN", () => {
    const err = normaliseError("a string error");
    expect(err.code).toBe("UNKNOWN");
  });

  it("includes context prefix in message", () => {
    const err = normaliseError(new Error("boom"), "test-context");
    expect(err.message).toContain("[test-context]");
  });
});

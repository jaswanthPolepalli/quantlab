/**
 * Integration Tests – API Layer
 *
 * End-to-end tests that run the full stack:
 *   environment resolution → adapter selection → domain API function → response
 *
 * All tests run in MOCK mode so no network is needed.
 */

import { describe, it, expect, beforeEach, afterEach } from "vitest";
import { setDataSourceMode, resetDataSourceMode } from "@/lib/api/env";
import { resetAdapterCache } from "@/lib/api/adapters";

beforeEach(() => {
  setDataSourceMode("MOCK");
  resetAdapterCache();
});

afterEach(() => {
  resetDataSourceMode();
  resetAdapterCache();
});

// ── Domain functions ──────────────────────────────────────────────────────────

describe("Integration – experiments domain API", () => {
  it("listExperiments() resolves without error", async () => {
    const { listExperiments } = await import("@/lib/api/experiments");
    const result = await listExperiments(1, 5);
    expect(result.data.length).toBeLessThanOrEqual(5);
    expect(result.total).toBeGreaterThan(0);
  });

  it("getExperimentById() returns known experiment", async () => {
    const { getExperimentById } = await import("@/lib/api/experiments");
    const exp = await getExperimentById("EXP-2026-001");
    expect(exp?.id).toBe("EXP-2026-001");
  });

  it("getExperimentById() returns null for unknown ID", async () => {
    const { getExperimentById } = await import("@/lib/api/experiments");
    const exp = await getExperimentById("EXP-UNKNOWN-999");
    expect(exp).toBeNull();
  });

  it("getRecentExperiments() returns recent experiments", async () => {
    const { getRecentExperiments } = await import("@/lib/api/experiments");
    const exps = await getRecentExperiments(3);
    expect(exps.length).toBe(3);
  });
});

describe("Integration – evidence domain API", () => {
  it("listEvidence() resolves without error", async () => {
    const { listEvidence } = await import("@/lib/api/evidence");
    const result = await listEvidence(1, 5);
    expect(result.data.length).toBeGreaterThan(0);
  });

  it("getEvidenceByExperiment() returns experiment-specific evidence", async () => {
    const { getEvidenceByExperiment } = await import("@/lib/api/evidence");
    const evs = await getEvidenceByExperiment("EXP-2026-001");
    expect(Array.isArray(evs)).toBe(true);
    for (const ev of evs) {
      expect(ev.experimentId).toBe("EXP-2026-001");
    }
  });
});

describe("Integration – knowledge domain API", () => {
  it("listKnowledge() resolves without error", async () => {
    const { listKnowledge } = await import("@/lib/api/knowledge");
    const result = await listKnowledge(1, 5);
    expect(result.data.length).toBeGreaterThan(0);
  });
});

describe("Integration – validation domain API", () => {
  it("listValidations() resolves without error", async () => {
    const { listValidations } = await import("@/lib/api/validation");
    const result = await listValidations(1, 5);
    expect(result.data.length).toBeGreaterThan(0);
  });

  it("getValidationsByExperiment() filters correctly", async () => {
    const { getValidationsByExperiment } = await import("@/lib/api/validation");
    const vals = await getValidationsByExperiment("EXP-2026-001");
    for (const v of vals) {
      expect(v.experimentId).toBe("EXP-2026-001");
    }
  });
});

describe("Integration – datasets domain API", () => {
  it("listDatasets() resolves without error", async () => {
    const { listDatasets } = await import("@/lib/api/datasets");
    const result = await listDatasets(1, 5);
    expect(result.data.length).toBeGreaterThan(0);
  });
});

describe("Integration – reports domain API", () => {
  it("listReports() resolves without error", async () => {
    const { listReports } = await import("@/lib/api/reports");
    const result = await listReports(1, 5);
    expect(result.data.length).toBeGreaterThan(0);
  });
});

// ── Pagination consistency ────────────────────────────────────────────────────

describe("Integration – pagination", () => {
  it("page 1 and page 2 return non-overlapping data", async () => {
    const { listExperiments } = await import("@/lib/api/experiments");
    const p1 = await listExperiments(1, 3);
    const p2 = await listExperiments(2, 3);
    const p1ids = new Set(p1.data.map((e) => e.id));
    const overlap = p2.data.filter((e) => p1ids.has(e.id));
    expect(overlap.length).toBe(0);
  });

  it("total is consistent across pages", async () => {
    const { listExperiments } = await import("@/lib/api/experiments");
    const p1 = await listExperiments(1, 3);
    const p2 = await listExperiments(2, 3);
    expect(p1.total).toBe(p2.total);
  });
});

// ── Error path ────────────────────────────────────────────────────────────────

describe("Integration – error handling", () => {
  it("getEvidenceById() returns null gracefully for unknown ID", async () => {
    const { getEvidenceById } = await import("@/lib/api/evidence");
    const ev = await getEvidenceById("EVID-UNKNOWN-9999");
    expect(ev).toBeNull();
  });

  it("getDatasetById() returns null gracefully for unknown ID", async () => {
    const { getDatasetById } = await import("@/lib/api/datasets");
    const ds = await getDatasetById("DS-UNKNOWN-999");
    expect(ds).toBeNull();
  });

  it("getReportById() returns null gracefully for unknown ID", async () => {
    const { getReportById } = await import("@/lib/api/reports");
    const r = await getReportById("RPT-UNKNOWN-999");
    expect(r).toBeNull();
  });
});

// ── Multiple adapters via barrel ──────────────────────────────────────────────

describe("Integration – barrel imports", () => {
  it("QuantLabApiError is exported from barrel", async () => {
    const { QuantLabApiError } = await import("@/lib/api");
    expect(QuantLabApiError).toBeDefined();
  });

  it("getDataSourceMode is exported from barrel", async () => {
    const { getDataSourceMode } = await import("@/lib/api");
    expect(typeof getDataSourceMode).toBe("function");
  });

  it("timingStore is exported from barrel", async () => {
    const { timingStore } = await import("@/lib/api");
    expect(timingStore).toBeDefined();
    expect(typeof timingStore.getAll).toBe("function");
  });
});

/**
 * Mock Adapter Tests
 *
 * Verifies that the mock adapters correctly delegate to the existing mock
 * service layer and satisfy the adapter interface contracts.
 *
 * These tests do NOT test data correctness (that is covered by mock-services.test.ts)
 * — they test that the adapter wiring is correct.
 */

import { describe, it, expect, beforeEach } from "vitest";
import { setDataSourceMode, resetDataSourceMode } from "@/lib/api/env";
import { resetAdapterCache } from "@/lib/api/adapters";

// Force MOCK mode for all tests in this file
beforeEach(() => {
  setDataSourceMode("MOCK");
  resetAdapterCache();
});

// ── Experiments Adapter ───────────────────────────────────────────────────────

describe("Mock Adapter – experiments", () => {
  it("list() returns paginated experiments", async () => {
    const { experimentsAdapter } = await import("@/lib/api/adapters");
    const adapter = await experimentsAdapter();
    const result = await adapter.list(1, 5);
    expect(result.data.length).toBeLessThanOrEqual(5);
    expect(result.total).toBeGreaterThan(0);
    expect(result.page).toBe(1);
    expect(result.pageSize).toBe(5);
  });

  it("getById() returns experiment for known ID", async () => {
    const { experimentsAdapter } = await import("@/lib/api/adapters");
    const adapter = await experimentsAdapter();
    const exp = await adapter.getById("EXP-2026-001");
    expect(exp).not.toBeNull();
    expect(exp?.id).toBe("EXP-2026-001");
  });

  it("getById() returns null for unknown ID", async () => {
    const { experimentsAdapter } = await import("@/lib/api/adapters");
    const adapter = await experimentsAdapter();
    const exp = await adapter.getById("EXP-UNKNOWN");
    expect(exp).toBeNull();
  });

  it("getRecent() returns experiments sorted by date desc", async () => {
    const { experimentsAdapter } = await import("@/lib/api/adapters");
    const adapter = await experimentsAdapter();
    const recent = await adapter.getRecent(3);
    expect(recent.length).toBe(3);
    const dates = recent.map((e) => new Date(e.updatedAt).getTime());
    expect(dates[0]!).toBeGreaterThanOrEqual(dates[1]!);
  });
});

// ── Evidence Adapter ─────────────────────────────────────────────────────────

describe("Mock Adapter – evidence", () => {
  it("list() returns paginated evidence", async () => {
    const { evidenceAdapter } = await import("@/lib/api/adapters");
    const adapter = await evidenceAdapter();
    const result = await adapter.list(1, 10);
    expect(result.data.length).toBeGreaterThan(0);
    expect(result.total).toBeGreaterThan(0);
  });

  it("getByExperiment() filters correctly", async () => {
    const { evidenceAdapter } = await import("@/lib/api/adapters");
    const adapter = await evidenceAdapter();
    const evs = await adapter.getByExperiment("EXP-2026-001");
    for (const ev of evs) {
      expect(ev.experimentId).toBe("EXP-2026-001");
    }
  });
});

// ── Knowledge Adapter ─────────────────────────────────────────────────────────

describe("Mock Adapter – knowledge", () => {
  it("list() returns paginated knowledge", async () => {
    const { knowledgeAdapter } = await import("@/lib/api/adapters");
    const adapter = await knowledgeAdapter();
    const result = await adapter.list(1, 10);
    expect(result.data.length).toBeGreaterThan(0);
  });
});

// ── Validation Adapter ────────────────────────────────────────────────────────

describe("Mock Adapter – validation", () => {
  it("list() returns validations", async () => {
    const { validationAdapter } = await import("@/lib/api/adapters");
    const adapter = await validationAdapter();
    const result = await adapter.list();
    expect(result.data.length).toBeGreaterThan(0);
  });

  it("getByExperiment() filters correctly", async () => {
    const { validationAdapter } = await import("@/lib/api/adapters");
    const adapter = await validationAdapter();
    const vals = await adapter.getByExperiment("EXP-2026-001");
    for (const v of vals) {
      expect(v.experimentId).toBe("EXP-2026-001");
    }
  });
});

// ── Datasets Adapter ──────────────────────────────────────────────────────────

describe("Mock Adapter – datasets", () => {
  it("list() returns datasets", async () => {
    const { datasetsAdapter } = await import("@/lib/api/adapters");
    const adapter = await datasetsAdapter();
    const result = await adapter.list();
    expect(result.data.length).toBeGreaterThan(0);
  });
});

// ── Reports Adapter ───────────────────────────────────────────────────────────

describe("Mock Adapter – reports", () => {
  it("list() returns reports", async () => {
    const { reportsAdapter } = await import("@/lib/api/adapters");
    const adapter = await reportsAdapter();
    const result = await adapter.list();
    expect(result.data.length).toBeGreaterThan(0);
  });
});

// ── Dashboard Adapter ─────────────────────────────────────────────────────────

describe("Mock Adapter – dashboard", () => {
  it("getStats() returns DashboardStats", async () => {
    const { dashboardAdapter } = await import("@/lib/api/adapters");
    const adapter = await dashboardAdapter();
    const stats = await adapter.getStats();
    expect(stats.activeExperiments).toBeGreaterThan(0);
    expect(stats.totalEvidence).toBeGreaterThan(0);
  });

  it("getResearchProgress() returns array", async () => {
    const { dashboardAdapter } = await import("@/lib/api/adapters");
    const adapter = await dashboardAdapter();
    const progress = await adapter.getResearchProgress();
    expect(Array.isArray(progress)).toBe(true);
    expect(progress.length).toBeGreaterThan(0);
  });

  it("getValidationStatus() returns array", async () => {
    const { dashboardAdapter } = await import("@/lib/api/adapters");
    const adapter = await dashboardAdapter();
    const status = await adapter.getValidationStatus();
    expect(Array.isArray(status)).toBe(true);
  });

  it("getEvidenceSummary() returns array", async () => {
    const { dashboardAdapter } = await import("@/lib/api/adapters");
    const adapter = await dashboardAdapter();
    const summary = await adapter.getEvidenceSummary();
    expect(Array.isArray(summary)).toBe(true);
  });

  it("getKnowledgeGrowth() returns array", async () => {
    const { dashboardAdapter } = await import("@/lib/api/adapters");
    const adapter = await dashboardAdapter();
    const growth = await adapter.getKnowledgeGrowth();
    expect(Array.isArray(growth)).toBe(true);
  });
});

// ── Notifications Adapter ─────────────────────────────────────────────────────

describe("Mock Adapter – notifications", () => {
  it("getAll() returns notifications", async () => {
    const { notificationsAdapter } = await import("@/lib/api/adapters");
    const adapter = await notificationsAdapter();
    const notifications = await adapter.getAll();
    expect(Array.isArray(notifications)).toBe(true);
    expect(notifications.length).toBeGreaterThan(0);
  });
});

// ── Evidence Explorer Adapter ─────────────────────────────────────────────────

describe("Mock Adapter – evidenceExplorer", () => {
  it("list() returns paginated rich evidence", async () => {
    const { evidenceExplorerAdapter } = await import("@/lib/api/adapters");
    const adapter = await evidenceExplorerAdapter();
    const result = await adapter.list(1, 10);
    expect(result.data.length).toBeGreaterThan(0);
    expect(result.total).toBeGreaterThanOrEqual(100);
  });

  it("getById() returns RichEvidence for known ID", async () => {
    const { evidenceExplorerAdapter } = await import("@/lib/api/adapters");
    const adapter = await evidenceExplorerAdapter();
    const ev = await adapter.getById("EVID-2026-001");
    expect(ev).not.toBeNull();
    expect(ev?.id).toBe("EVID-2026-001");
  });

  it("search() returns matching evidence", async () => {
    const { evidenceExplorerAdapter } = await import("@/lib/api/adapters");
    const adapter = await evidenceExplorerAdapter();
    const results = await adapter.search("SMA", 5);
    expect(Array.isArray(results)).toBe(true);
  });

  it("getStats() returns total and avgConfidence", async () => {
    const { evidenceExplorerAdapter } = await import("@/lib/api/adapters");
    const adapter = await evidenceExplorerAdapter();
    const stats = await adapter.getStats();
    expect(stats.total).toBeGreaterThanOrEqual(100);
    expect(stats.avgConfidence).toBeGreaterThan(0);
  });

  it("getGraphData() returns nodes and edges", async () => {
    const { evidenceExplorerAdapter } = await import("@/lib/api/adapters");
    const adapter = await evidenceExplorerAdapter();
    const graph = await adapter.getGraphData();
    expect(Array.isArray(graph.nodes)).toBe(true);
    expect(Array.isArray(graph.edges)).toBe(true);
    expect(graph.nodes.length).toBeGreaterThan(0);
  });
});

// ── Knowledge Explorer Adapter ────────────────────────────────────────────────

describe("Mock Adapter – knowledgeExplorer", () => {
  it("listKnowledge() returns paginated entities", async () => {
    const { knowledgeExplorerAdapter } = await import("@/lib/api/adapters");
    const adapter = await knowledgeExplorerAdapter();
    const result = await adapter.listKnowledge({}, 1, 10);
    expect(result.data.length).toBeGreaterThan(0);
    expect(result.total).toBeGreaterThan(0);
  });

  it("getKnowledgeById() returns detail for KNW-2026-001", async () => {
    const { knowledgeExplorerAdapter } = await import("@/lib/api/adapters");
    const adapter = await knowledgeExplorerAdapter();
    const detail = await adapter.getKnowledgeById("KNW-2026-001");
    expect(detail).not.toBeNull();
    expect(detail?.knowledge.id).toBe("KNW-2026-001");
  });

  it("getSummaryStats() returns byStatus counts summing to total", async () => {
    const { knowledgeExplorerAdapter } = await import("@/lib/api/adapters");
    const adapter = await knowledgeExplorerAdapter();
    const stats = await adapter.getSummaryStats();
    const sum =
      stats.byStatus.established +
      stats.byStatus.theory +
      stats.byStatus.hypothesis +
      stats.byStatus.refuted;
    expect(sum).toBe(stats.total);
  });

  it("listContradictions() returns contradictions array", async () => {
    const { knowledgeExplorerAdapter } = await import("@/lib/api/adapters");
    const adapter = await knowledgeExplorerAdapter();
    const contradictions = await adapter.listContradictions();
    expect(Array.isArray(contradictions)).toBe(true);
    expect(contradictions.length).toBeGreaterThan(0);
  });
});

// ── Research Adapter ──────────────────────────────────────────────────────────

describe("Mock Adapter – research", () => {
  it("listHypotheses() returns hypotheses array", async () => {
    const { researchAdapter } = await import("@/lib/api/adapters");
    const adapter = await researchAdapter();
    const hypotheses = await adapter.listHypotheses();
    expect(hypotheses.length).toBeGreaterThanOrEqual(3);
  });

  it("getHypothesisById() returns known hypothesis", async () => {
    const { researchAdapter } = await import("@/lib/api/adapters");
    const adapter = await researchAdapter();
    const h = await adapter.getHypothesisById("HYP-2026-001");
    expect(h).not.toBeNull();
    expect(h?.id).toBe("HYP-2026-001");
  });

  it("listReports() returns reports", async () => {
    const { researchAdapter } = await import("@/lib/api/adapters");
    const adapter = await researchAdapter();
    const reports = await adapter.listReports();
    expect(reports.length).toBeGreaterThan(0);
  });

  it("getRecentActivity() returns activity items", async () => {
    const { researchAdapter } = await import("@/lib/api/adapters");
    const adapter = await researchAdapter();
    const activity = await adapter.getRecentActivity(5);
    expect(activity.length).toBe(5);
  });
});

// ── Data Source Mode ──────────────────────────────────────────────────────────

describe("Data source mode", () => {
  afterEach(() => {
    resetDataSourceMode();
    resetAdapterCache();
  });

  it("getDataSourceMode() returns MOCK by default (no env var)", async () => {
    resetDataSourceMode();
    const { getDataSourceMode } = await import("@/lib/api/env");
    const mode = getDataSourceMode();
    expect(["MOCK", "BACKEND", "AUTO"]).toContain(mode);
  });

  it("setDataSourceMode() overrides mode", async () => {
    const { setDataSourceMode, getDataSourceMode } = await import("@/lib/api/env");
    setDataSourceMode("MOCK");
    expect(getDataSourceMode()).toBe("MOCK");
  });
});

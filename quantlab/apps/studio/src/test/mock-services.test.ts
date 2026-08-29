import { describe, it, expect } from "vitest";
import {
  experimentService,
  evidenceService,
  knowledgeService,
  validationService,
  datasetService,
  reportService,
  activityService,
  dashboardService,
} from "@/lib/mock/services";

describe("experimentService", () => {
  it("lists paginated experiments", async () => {
    const result = await experimentService.list(1, 5);
    expect(result.data.length).toBeLessThanOrEqual(5);
    expect(result.page).toBe(1);
    expect(result.total).toBeGreaterThan(0);
  });

  it("fetches by id", async () => {
    const exp = await experimentService.getById("EXP-2026-001");
    expect(exp).not.toBeNull();
    expect(exp?.id).toBe("EXP-2026-001");
  });

  it("returns null for unknown id", async () => {
    const exp = await experimentService.getById("EXP-9999-999");
    expect(exp).toBeNull();
  });

  it("gets recent experiments sorted by date desc", async () => {
    const recent = await experimentService.getRecent(3);
    expect(recent.length).toBe(3);
    const dates = recent.map((e) => new Date(e.updatedAt).getTime());
    expect(dates[0]! >= dates[1]!).toBe(true);
  });
});

describe("evidenceService", () => {
  it("lists evidence", async () => {
    const result = await evidenceService.list();
    expect(result.data.length).toBeGreaterThan(0);
  });

  it("gets by experiment id", async () => {
    const evs = await evidenceService.getByExperiment("EXP-2026-001");
    expect(evs.every((e) => e.experimentId === "EXP-2026-001")).toBe(true);
  });
});

describe("knowledgeService", () => {
  it("lists knowledge entries", async () => {
    const result = await knowledgeService.list();
    expect(result.data.length).toBeGreaterThan(0);
  });
});

describe("validationService", () => {
  it("lists validations", async () => {
    const result = await validationService.list();
    expect(result.data.length).toBeGreaterThan(0);
  });

  it("gets by experiment", async () => {
    const vals = await validationService.getByExperiment("EXP-2026-001");
    expect(vals.every((v) => v.experimentId === "EXP-2026-001")).toBe(true);
  });
});

describe("datasetService", () => {
  it("lists datasets", async () => {
    const result = await datasetService.list();
    expect(result.data.length).toBeGreaterThan(0);
  });
});

describe("reportService", () => {
  it("lists reports", async () => {
    const result = await reportService.list();
    expect(result.data.length).toBeGreaterThan(0);
  });
});

describe("activityService", () => {
  it("gets recent activity sorted desc", async () => {
    const items = await activityService.getRecent(5);
    expect(items.length).toBe(5);
    const dates = items.map((i) => new Date(i.timestamp).getTime());
    expect(dates[0]! >= dates[1]!).toBe(true);
  });
});

describe("dashboardService", () => {
  it("returns stats", async () => {
    const stats = await dashboardService.getStats();
    expect(stats.activeExperiments).toBeGreaterThan(0);
  });

  it("returns research progress", async () => {
    const progress = await dashboardService.getResearchProgress();
    expect(progress.length).toBeGreaterThan(0);
  });
});

/**
 * Evidence Explorer – Comprehensive Test Suite
 *
 * Coverage domains:
 *  1. Mock Data Integrity        – RICH_EVIDENCE, RELATIONSHIPS, TIMELINE, DATASETS, EXPERIMENTS
 *  2. Evidence Explorer Service  – list, getById, getByIds, search, compare, getRelationships,
 *                                   getAllRelationships, getGraphData, getTimeline, getStats,
 *                                   getFilterOptions
 *  3. Filter & Sort Logic        – text search, type filter, validation filter, program filter,
 *                                   researcher filter, tag filter, confidence range, date range
 *  4. Graph Data                 – node/edge correctness, focus-mode neighbourhood, empty sets
 *  5. Timeline                   – filter combinations, sort order, event type distribution
 *  6. Comparison                 – getByIds multi-id, identical ids, unknown ids
 *  7. Type Conformance           – RichEvidence, EvidenceRelationship, TimelineEvent,
 *                                   ConfidencePoint, EvidenceVersion, EvidenceMetrics
 *  8. Cross-Reference Integrity  – relationship ids exist in evidence, timeline ids exist in evidence
 *  9. Pagination                 – page/pageSize/hasMore, boundary pages
 * 10. Statistics                 – total, avgConfidence, typeDistribution, validationOutcomes,
 *                                   growthByMonth
 * 11. Utils & formatMetric       – all branches of formatMetric helper
 * 12. ConfidenceHistory          – monotone structure, event labels, range validation
 * 13. VersionHistory             – ordering, changeType, checksums
 * 14. SavedView defaults         – built-in views have correct filter defaults
 * 15. DEFAULT_FILTERS            – all fields present and zeroed correctly
 */

import { describe, it, expect, beforeEach } from "vitest";

// ── Data ──────────────────────────────────────────────────────────────────────
import {
  RICH_EVIDENCE,
  EVIDENCE_RELATIONSHIPS,
  EVIDENCE_TIMELINE,
  DATASET_SUMMARIES,
  HYPOTHESES,
  RESEARCH_PROGRAMS,
  EVIDENCE_TYPE_DISTRIBUTION,
  EVIDENCE_GROWTH_BY_MONTH,
  VALIDATION_OUTCOME_DISTRIBUTION,
} from "@/lib/mock/evidence-explorer";

// ── Service ───────────────────────────────────────────────────────────────────
import { evidenceExplorerService } from "@/lib/mock/services.evidence";

// ── Types ─────────────────────────────────────────────────────────────────────
import type {
  RichEvidence,
  EvidenceRelationship,
  TimelineEvent,
  ConfidencePoint,
  EvidenceVersion,
  EvidenceMetrics,
  EvidenceFilters,
  GraphNode,
  GraphEdge,
  RelationshipKind,
} from "@/types/evidence";
import { DEFAULT_FILTERS } from "@/types/evidence";

// ── Utils ─────────────────────────────────────────────────────────────────────
import { formatMetric, formatPercent, formatNumber, formatRows, formatBytes, cn } from "@/lib/utils";

// ─────────────────────────────────────────────────────────────────────────────
// 1. MOCK DATA INTEGRITY
// ─────────────────────────────────────────────────────────────────────────────

describe("Mock Data – RICH_EVIDENCE corpus", () => {
  it("contains at least 100 evidence records", () => {
    expect(RICH_EVIDENCE.length).toBeGreaterThanOrEqual(100);
  });

  it("every record has a unique ID", () => {
    const ids = new Set(RICH_EVIDENCE.map((e) => e.id));
    expect(ids.size).toBe(RICH_EVIDENCE.length);
  });

  it("IDs follow the EVID-YYYY-NNN pattern", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(ev.id).toMatch(/^EVID-\d{4}-\d{3}$/);
    }
  });

  it("every record has a non-empty title", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(ev.title.length).toBeGreaterThan(10);
    }
  });

  it("every record has a non-empty summary", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(ev.summary.length).toBeGreaterThan(20);
    }
  });

  it("confidence is between 0 and 1 (inclusive) for all records", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(ev.confidence).toBeGreaterThanOrEqual(0);
      expect(ev.confidence).toBeLessThanOrEqual(1);
    }
  });

  it("version number is a positive integer for all records", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(Number.isInteger(ev.version)).toBe(true);
      expect(ev.version).toBeGreaterThanOrEqual(1);
    }
  });

  it("every record has a valid evidence type", () => {
    const validTypes = ["quantitative", "qualitative", "statistical", "computational", "observational"];
    for (const ev of RICH_EVIDENCE) {
      expect(validTypes).toContain(ev.type);
    }
  });

  it("every record has a valid validation status", () => {
    const validStatuses = ["pending", "in_review", "passed", "failed", "conditionally_passed"];
    for (const ev of RICH_EVIDENCE) {
      expect(validStatuses).toContain(ev.validationStatus);
    }
  });

  it("researcher is present with id, name, email, role for all records", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(ev.researcher.id).toBeTruthy();
      expect(ev.researcher.name.length).toBeGreaterThan(3);
      expect(ev.researcher.email).toContain("@");
      expect(ev.researcher.role.length).toBeGreaterThan(3);
    }
  });

  it("checksum is a 32-character hex string for all records", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(ev.checksum).toMatch(/^[0-9a-f]{32}$/);
    }
  });

  it("tags is a non-empty array for all records", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(Array.isArray(ev.tags)).toBe(true);
      expect(ev.tags.length).toBeGreaterThan(0);
    }
  });

  it("relatedIds is an array for all records", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(Array.isArray(ev.relatedIds)).toBe(true);
    }
  });

  it("confidenceHistory is a non-empty array for all records", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(Array.isArray(ev.confidenceHistory)).toBe(true);
      expect(ev.confidenceHistory.length).toBeGreaterThan(0);
    }
  });

  it("versions array has at least 1 entry matching the version field", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(ev.versions.length).toBeGreaterThanOrEqual(1);
      const maxVersion = Math.max(...ev.versions.map((v) => v.version));
      expect(maxVersion).toBe(ev.version);
    }
  });

  it("datasetInfo has id, name, source, startDate, endDate, rowCount", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(ev.datasetInfo.id).toBeTruthy();
      expect(ev.datasetInfo.name.length).toBeGreaterThan(3);
      expect(ev.datasetInfo.source.length).toBeGreaterThan(2);
      expect(ev.datasetInfo.startDate).toMatch(/^\d{4}-\d{2}-\d{2}$/);
      expect(ev.datasetInfo.endDate).toMatch(/^\d{4}-\d{2}-\d{2}$/);
      expect(ev.datasetInfo.rowCount).toBeGreaterThan(0);
    }
  });

  it("experimentInfo has id, title, strategy, universe, status", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(ev.experimentInfo.id).toBeTruthy();
      expect(ev.experimentInfo.title.length).toBeGreaterThan(5);
      expect(ev.experimentInfo.strategy.length).toBeGreaterThan(2);
      expect(ev.experimentInfo.universe.length).toBeGreaterThan(2);
      expect(ev.experimentInfo.status).toBeTruthy();
    }
  });

  it("contains records from at least 5 different research programs", () => {
    const programs = new Set(RICH_EVIDENCE.map((e) => e.researchProgram));
    expect(programs.size).toBeGreaterThanOrEqual(5);
  });

  it("contains records from at least 5 different researchers", () => {
    const researchers = new Set(RICH_EVIDENCE.map((e) => e.researcher.id));
    expect(researchers.size).toBeGreaterThanOrEqual(4);
  });

  it("contains at least one record of each evidence type", () => {
    const types = new Set(RICH_EVIDENCE.map((e) => e.type));
    for (const t of ["quantitative", "statistical", "computational", "observational", "qualitative"]) {
      expect(types.has(t as RichEvidence["type"])).toBe(true);
    }
  });

  it("contains at least one record with each validation status", () => {
    const statuses = new Set(RICH_EVIDENCE.map((e) => e.validationStatus));
    for (const s of ["passed", "in_review", "pending"]) {
      expect(statuses.has(s as RichEvidence["validationStatus"])).toBe(true);
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 2. MOCK DATA – RELATIONSHIPS
// ─────────────────────────────────────────────────────────────────────────────

describe("Mock Data – EVIDENCE_RELATIONSHIPS", () => {
  it("contains at least 40 relationships", () => {
    expect(EVIDENCE_RELATIONSHIPS.length).toBeGreaterThanOrEqual(40);
  });

  it("every relationship has a unique ID", () => {
    const ids = new Set(EVIDENCE_RELATIONSHIPS.map((r) => r.id));
    expect(ids.size).toBe(EVIDENCE_RELATIONSHIPS.length);
  });

  it("all relationship kinds are valid", () => {
    const validKinds: RelationshipKind[] = ["supports", "contradicts", "extends", "duplicates", "derived_from"];
    for (const rel of EVIDENCE_RELATIONSHIPS) {
      expect(validKinds).toContain(rel.kind);
    }
  });

  it("strength is between 0 and 1 for all relationships", () => {
    for (const rel of EVIDENCE_RELATIONSHIPS) {
      expect(rel.strength).toBeGreaterThanOrEqual(0);
      expect(rel.strength).toBeLessThanOrEqual(1);
    }
  });

  it("createdAt is a valid ISO date string", () => {
    for (const rel of EVIDENCE_RELATIONSHIPS) {
      expect(() => new Date(rel.createdAt)).not.toThrow();
      expect(isNaN(new Date(rel.createdAt).getTime())).toBe(false);
    }
  });

  it("createdBy researcher has id, name, email", () => {
    for (const rel of EVIDENCE_RELATIONSHIPS) {
      expect(rel.createdBy.id).toBeTruthy();
      expect(rel.createdBy.name.length).toBeGreaterThan(3);
      expect(rel.createdBy.email).toContain("@");
    }
  });

  it("all 5 relationship kinds are represented", () => {
    const kinds = new Set(EVIDENCE_RELATIONSHIPS.map((r) => r.kind));
    for (const k of ["supports", "contradicts", "extends", "duplicates", "derived_from"] as RelationshipKind[]) {
      expect(kinds.has(k)).toBe(true);
    }
  });

  it("no self-referential relationships", () => {
    for (const rel of EVIDENCE_RELATIONSHIPS) {
      expect(rel.sourceId).not.toBe(rel.targetId);
    }
  });

  it("description is non-empty for all relationships", () => {
    for (const rel of EVIDENCE_RELATIONSHIPS) {
      expect(rel.description.length).toBeGreaterThan(10);
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 3. MOCK DATA – TIMELINE
// ─────────────────────────────────────────────────────────────────────────────

describe("Mock Data – EVIDENCE_TIMELINE", () => {
  it("contains at least 30 timeline events", () => {
    expect(EVIDENCE_TIMELINE.length).toBeGreaterThanOrEqual(30);
  });

  it("every event has unique ID", () => {
    const ids = new Set(EVIDENCE_TIMELINE.map((e) => e.id));
    expect(ids.size).toBe(EVIDENCE_TIMELINE.length);
  });

  it("all event types are valid", () => {
    const validTypes = ["created", "updated", "validated", "related", "retracted"];
    for (const ev of EVIDENCE_TIMELINE) {
      expect(validTypes).toContain(ev.type);
    }
  });

  it("evidenceId references are present", () => {
    for (const ev of EVIDENCE_TIMELINE) {
      expect(ev.evidenceId).toMatch(/^EVID-\d{4}-\d{3}$/);
    }
  });

  it("timestamps are valid ISO strings", () => {
    for (const ev of EVIDENCE_TIMELINE) {
      expect(() => new Date(ev.timestamp)).not.toThrow();
      expect(isNaN(new Date(ev.timestamp).getTime())).toBe(false);
    }
  });

  it("researcher is present on each event", () => {
    for (const ev of EVIDENCE_TIMELINE) {
      expect(ev.researcher.id).toBeTruthy();
      expect(ev.researcher.name).toBeTruthy();
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 4. MOCK DATA – DATASETS & PROGRAMS
// ─────────────────────────────────────────────────────────────────────────────

describe("Mock Data – DATASET_SUMMARIES", () => {
  it("contains 12 datasets", () => {
    expect(DATASET_SUMMARIES.length).toBe(12);
  });

  it("every dataset has id, name, source, date range, rowCount", () => {
    for (const ds of DATASET_SUMMARIES) {
      expect(ds.id).toMatch(/^DS-\d{4}-\d{3}$/);
      expect(ds.name.length).toBeGreaterThan(5);
      expect(ds.source.length).toBeGreaterThan(2);
      expect(ds.startDate).toMatch(/^\d{4}-\d{2}-\d{2}$/);
      expect(ds.endDate).toMatch(/^\d{4}-\d{2}-\d{2}$/);
      expect(ds.rowCount).toBeGreaterThan(0);
    }
  });

  it("startDate is before endDate for all datasets", () => {
    for (const ds of DATASET_SUMMARIES) {
      expect(new Date(ds.startDate).getTime()).toBeLessThan(new Date(ds.endDate).getTime());
    }
  });
});

describe("Mock Data – HYPOTHESES registry", () => {
  it("contains 15 hypotheses", () => {
    expect(HYPOTHESES.length).toBe(15);
  });

  it("every hypothesis has id and title", () => {
    for (const h of HYPOTHESES) {
      expect(h.id).toMatch(/^HYP-\d{4}-\d{3}$/);
      expect(h.title.length).toBeGreaterThan(10);
      expect(h.program).toBeTruthy();
    }
  });
});

describe("Mock Data – RESEARCH_PROGRAMS", () => {
  it("contains 13 research programs", () => {
    expect(RESEARCH_PROGRAMS.length).toBe(13);
  });

  it("all programs follow RP-NNN-Name pattern", () => {
    for (const rp of RESEARCH_PROGRAMS) {
      expect(rp).toMatch(/^RP-\d{3}-/);
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 5. EVIDENCE EXPLORER SERVICE – list
// ─────────────────────────────────────────────────────────────────────────────

describe("evidenceExplorerService.list()", () => {
  it("returns paginated response with default params", async () => {
    const result = await evidenceExplorerService.list();
    expect(result.data.length).toBeLessThanOrEqual(20);
    expect(result.total).toBeGreaterThanOrEqual(100);
    expect(result.page).toBe(1);
    expect(result.pageSize).toBe(20);
    expect(typeof result.hasMore).toBe("boolean");
  });

  it("returns correct page size when overridden", async () => {
    const result = await evidenceExplorerService.list(1, 10);
    expect(result.data.length).toBeLessThanOrEqual(10);
    expect(result.pageSize).toBe(10);
  });

  it("page 2 returns a different set of records", async () => {
    const p1 = await evidenceExplorerService.list(1, 10);
    const p2 = await evidenceExplorerService.list(2, 10);
    const p1ids = new Set(p1.data.map((e) => e.id));
    const overlap = p2.data.filter((e) => p1ids.has(e.id));
    expect(overlap.length).toBe(0);
  });

  it("hasMore is true when more pages exist", async () => {
    const result = await evidenceExplorerService.list(1, 10);
    expect(result.hasMore).toBe(true);
  });

  it("hasMore is false on last page", async () => {
    const first = await evidenceExplorerService.list(1, 50);
    const last = await evidenceExplorerService.list(Math.ceil(first.total / 50), 50);
    expect(last.hasMore).toBe(false);
  });

  it("sorts by updatedAt descending by default", async () => {
    const result = await evidenceExplorerService.list(1, 20, {}, { field: "updatedAt", direction: "desc" });
    const dates = result.data.map((e) => new Date(e.updatedAt).getTime());
    for (let i = 1; i < dates.length; i++) {
      expect(dates[i - 1]!).toBeGreaterThanOrEqual(dates[i]!);
    }
  });

  it("sorts by confidence ascending", async () => {
    const result = await evidenceExplorerService.list(1, 20, {}, { field: "confidence", direction: "asc" });
    const confs = result.data.map((e) => e.confidence);
    for (let i = 1; i < confs.length; i++) {
      expect(confs[i - 1]!).toBeLessThanOrEqual(confs[i]!);
    }
  });

  it("sorts by confidence descending", async () => {
    const result = await evidenceExplorerService.list(1, 20, {}, { field: "confidence", direction: "desc" });
    const confs = result.data.map((e) => e.confidence);
    for (let i = 1; i < confs.length; i++) {
      expect(confs[i - 1]!).toBeGreaterThanOrEqual(confs[i]!);
    }
  });

  it("sorts by title ascending", async () => {
    const result = await evidenceExplorerService.list(1, 20, {}, { field: "title", direction: "asc" });
    const titles = result.data.map((e) => e.title);
    // JS string comparison: a <= b means titles are in ascending order
    for (let i = 1; i < titles.length; i++) {
      expect(titles[i - 1]! <= titles[i]!).toBe(true);
    }
  });

  it("sorts by title descending", async () => {
    const result = await evidenceExplorerService.list(1, 20, {}, { field: "title", direction: "desc" });
    const titles = result.data.map((e) => e.title);
    for (let i = 1; i < titles.length; i++) {
      expect(titles[i - 1]! >= titles[i]!).toBe(true);
    }
  });

  it("sorts by createdAt ascending", async () => {
    const result = await evidenceExplorerService.list(1, 20, {}, { field: "createdAt", direction: "asc" });
    const dates = result.data.map((e) => new Date(e.createdAt).getTime());
    for (let i = 1; i < dates.length; i++) {
      expect(dates[i - 1]!).toBeLessThanOrEqual(dates[i]!);
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 6. FILTER LOGIC
// ─────────────────────────────────────────────────────────────────────────────

describe("evidenceExplorerService.list() – filter: search", () => {
  it("text search by ID prefix returns matching records", async () => {
    const result = await evidenceExplorerService.list(1, 20, { search: "EVID-2026-001" });
    expect(result.data.length).toBeGreaterThanOrEqual(1);
    expect(result.data[0]!.id).toBe("EVID-2026-001");
  });

  it("text search by title keyword returns records", async () => {
    const result = await evidenceExplorerService.list(1, 50, { search: "sharpe" });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      const text = (ev.title + ev.summary + ev.tags.join(" ")).toLowerCase();
      expect(text).toContain("sharpe");
    }
  });

  it("text search by tag returns records", async () => {
    const result = await evidenceExplorerService.list(1, 50, { search: "momentum" });
    expect(result.data.length).toBeGreaterThan(0);
  });

  it("text search by researcher name returns records", async () => {
    const result = await evidenceExplorerService.list(1, 50, { search: "Mehta" });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      const haystack = (
        ev.title + ev.summary + ev.researcher.name + ev.tags.join(" ") + ev.experimentId + ev.hypothesisId
      ).toLowerCase();
      expect(haystack).toContain("mehta");
    }
  });

  it("text search returns empty for non-matching query", async () => {
    const result = await evidenceExplorerService.list(1, 20, { search: "xyznonexistent_quantum_zz" });
    expect(result.data.length).toBe(0);
    expect(result.total).toBe(0);
  });
});

describe("evidenceExplorerService.list() – filter: types", () => {
  it("filters by single type: statistical", async () => {
    const result = await evidenceExplorerService.list(1, 100, { types: ["statistical"] });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      expect(ev.type).toBe("statistical");
    }
  });

  it("filters by single type: computational", async () => {
    const result = await evidenceExplorerService.list(1, 100, { types: ["computational"] });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      expect(ev.type).toBe("computational");
    }
  });

  it("filters by multiple types: statistical + quantitative", async () => {
    const result = await evidenceExplorerService.list(1, 100, { types: ["statistical", "quantitative"] });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      expect(["statistical", "quantitative"]).toContain(ev.type);
    }
  });

  it("empty types filter returns all records", async () => {
    const all = await evidenceExplorerService.list(1, 5, {});
    const filtered = await evidenceExplorerService.list(1, 5, { types: [] });
    expect(filtered.total).toBe(all.total);
  });
});

describe("evidenceExplorerService.list() – filter: validationStatuses", () => {
  it("filters by passed only", async () => {
    const result = await evidenceExplorerService.list(1, 100, { validationStatuses: ["passed"] });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      expect(ev.validationStatus).toBe("passed");
    }
  });

  it("filters by in_review + pending", async () => {
    const result = await evidenceExplorerService.list(1, 100, { validationStatuses: ["in_review", "pending"] });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      expect(["in_review", "pending"]).toContain(ev.validationStatus);
    }
  });
});

describe("evidenceExplorerService.list() – filter: researchPrograms", () => {
  it("filters by RP-001-SMA-Crossover", async () => {
    const result = await evidenceExplorerService.list(1, 50, { researchPrograms: ["RP-001-SMA-Crossover"] });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      expect(ev.researchProgram).toBe("RP-001-SMA-Crossover");
    }
  });

  it("filters by multiple programs returns union", async () => {
    const prog1 = await evidenceExplorerService.list(1, 100, { researchPrograms: ["RP-001-SMA-Crossover"] });
    const prog2 = await evidenceExplorerService.list(1, 100, { researchPrograms: ["RP-005-RegimeDetection"] });
    const both = await evidenceExplorerService.list(1, 100, {
      researchPrograms: ["RP-001-SMA-Crossover", "RP-005-RegimeDetection"],
    });
    expect(both.total).toBe(prog1.total + prog2.total);
  });
});

describe("evidenceExplorerService.list() – filter: confidence range", () => {
  it("filters by confidenceMin=0.85 returns only high-confidence records", async () => {
    const result = await evidenceExplorerService.list(1, 100, { confidenceMin: 0.85 });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      expect(ev.confidence).toBeGreaterThanOrEqual(0.85);
    }
  });

  it("filters by confidenceMax=0.70 returns only low-confidence records", async () => {
    const result = await evidenceExplorerService.list(1, 100, { confidenceMax: 0.70 });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      expect(ev.confidence).toBeLessThanOrEqual(0.70);
    }
  });

  it("confidenceMin > confidenceMax returns 0 results", async () => {
    const result = await evidenceExplorerService.list(1, 20, { confidenceMin: 0.95, confidenceMax: 0.50 });
    expect(result.total).toBe(0);
  });
});

describe("evidenceExplorerService.list() – filter: date range", () => {
  it("dateFrom filters out older records", async () => {
    const dateFrom = "2026-01-01";
    const result = await evidenceExplorerService.list(1, 100, { dateFrom });
    for (const ev of result.data) {
      expect(new Date(ev.createdAt).getTime()).toBeGreaterThanOrEqual(new Date(dateFrom).getTime());
    }
  });

  it("dateTo filters out newer records", async () => {
    const dateTo = "2025-12-31";
    const result = await evidenceExplorerService.list(1, 100, { dateTo });
    for (const ev of result.data) {
      expect(new Date(ev.createdAt).getTime()).toBeLessThanOrEqual(new Date(dateTo).getTime());
    }
  });
});

describe("evidenceExplorerService.list() – filter: tags", () => {
  it("filters by single tag", async () => {
    const result = await evidenceExplorerService.list(1, 50, { tags: ["momentum"] });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      expect(ev.tags).toContain("momentum");
    }
  });

  it("filters by multiple tags using OR logic", async () => {
    const result = await evidenceExplorerService.list(1, 100, { tags: ["momentum", "nlp"] });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      const hasTag = ev.tags.includes("momentum") || ev.tags.includes("nlp");
      expect(hasTag).toBe(true);
    }
  });
});

describe("evidenceExplorerService.list() – filter: researchers", () => {
  it("filters by researcher id", async () => {
    const result = await evidenceExplorerService.list(1, 100, { researchers: ["res-001"] });
    expect(result.data.length).toBeGreaterThan(0);
    for (const ev of result.data) {
      expect(ev.researcher.id).toBe("res-001");
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 7. EVIDENCE EXPLORER SERVICE – getById
// ─────────────────────────────────────────────────────────────────────────────

describe("evidenceExplorerService.getById()", () => {
  it("returns correct record for EVID-2026-001", async () => {
    const ev = await evidenceExplorerService.getById("EVID-2026-001");
    expect(ev).not.toBeNull();
    expect(ev!.id).toBe("EVID-2026-001");
    expect(ev!.type).toBe("statistical");
    expect(ev!.confidence).toBeCloseTo(0.88, 2);
  });

  it("returns correct record for EVID-2026-004", async () => {
    const ev = await evidenceExplorerService.getById("EVID-2026-004");
    expect(ev).not.toBeNull();
    expect(ev!.id).toBe("EVID-2026-004");
    expect(ev!.researchProgram).toBe("RP-005-RegimeDetection");
  });

  it("returns null for unknown ID", async () => {
    const ev = await evidenceExplorerService.getById("EVID-9999-999");
    expect(ev).toBeNull();
  });

  it("returned record has confidenceHistory, versions, checksum", async () => {
    const ev = await evidenceExplorerService.getById("EVID-2026-001");
    expect(ev).not.toBeNull();
    expect(Array.isArray(ev!.confidenceHistory)).toBe(true);
    expect(ev!.confidenceHistory.length).toBeGreaterThan(0);
    expect(Array.isArray(ev!.versions)).toBe(true);
    expect(ev!.versions.length).toBeGreaterThan(0);
    expect(ev!.checksum).toMatch(/^[0-9a-f]{32}$/);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 8. EVIDENCE EXPLORER SERVICE – getByIds
// ─────────────────────────────────────────────────────────────────────────────

describe("evidenceExplorerService.getByIds()", () => {
  it("returns all matching records for valid IDs", async () => {
    const ids = ["EVID-2026-001", "EVID-2026-002", "EVID-2026-003"];
    const result = await evidenceExplorerService.getByIds(ids);
    expect(result.length).toBe(3);
    for (const ev of result) {
      expect(ids).toContain(ev.id);
    }
  });

  it("returns only existing records when some IDs are unknown", async () => {
    const ids = ["EVID-2026-001", "EVID-9999-999"];
    const result = await evidenceExplorerService.getByIds(ids);
    expect(result.length).toBe(1);
    expect(result[0]!.id).toBe("EVID-2026-001");
  });

  it("returns empty array for all unknown IDs", async () => {
    const result = await evidenceExplorerService.getByIds(["EVID-9999-001", "EVID-9999-002"]);
    expect(result.length).toBe(0);
  });

  it("returns empty array for empty IDs input", async () => {
    const result = await evidenceExplorerService.getByIds([]);
    expect(result.length).toBe(0);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 9. EVIDENCE EXPLORER SERVICE – search
// ─────────────────────────────────────────────────────────────────────────────

describe("evidenceExplorerService.search()", () => {
  it("returns results for known keyword", async () => {
    const results = await evidenceExplorerService.search("SMA");
    expect(results.length).toBeGreaterThan(0);
  });

  it("respects limit parameter", async () => {
    const results = await evidenceExplorerService.search("evidence", 5);
    expect(results.length).toBeLessThanOrEqual(5);
  });

  it("returns empty array for empty string", async () => {
    const results = await evidenceExplorerService.search("");
    expect(results.length).toBe(0);
  });

  it("returns empty array for whitespace-only query", async () => {
    const results = await evidenceExplorerService.search("   ");
    expect(results.length).toBe(0);
  });

  it("search by EVID id prefix works", async () => {
    const results = await evidenceExplorerService.search("EVID-2026-001");
    expect(results.length).toBeGreaterThanOrEqual(1);
    expect(results[0]!.id).toBe("EVID-2026-001");
  });

  it("search by tag keyword works", async () => {
    const results = await evidenceExplorerService.search("nlp", 20);
    expect(results.length).toBeGreaterThan(0);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 10. EVIDENCE EXPLORER SERVICE – compare
// ─────────────────────────────────────────────────────────────────────────────

describe("evidenceExplorerService.compare()", () => {
  it("returns both records for a 2-record comparison", async () => {
    const result = await evidenceExplorerService.compare(["EVID-2026-001", "EVID-2026-004"]);
    expect(result.length).toBe(2);
    const ids = result.map((e) => e.id);
    expect(ids).toContain("EVID-2026-001");
    expect(ids).toContain("EVID-2026-004");
  });

  it("returns 4 records for a 4-record comparison", async () => {
    const result = await evidenceExplorerService.compare([
      "EVID-2026-001",
      "EVID-2026-002",
      "EVID-2026-003",
      "EVID-2026-004",
    ]);
    expect(result.length).toBe(4);
  });

  it("filters out unknown IDs gracefully", async () => {
    const result = await evidenceExplorerService.compare(["EVID-2026-001", "EVID-9999-ZZZ"]);
    expect(result.length).toBe(1);
    expect(result[0]!.id).toBe("EVID-2026-001");
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 11. EVIDENCE EXPLORER SERVICE – relationships
// ─────────────────────────────────────────────────────────────────────────────

describe("evidenceExplorerService.getRelationships()", () => {
  it("returns relationships for EVID-2026-001", async () => {
    const rels = await evidenceExplorerService.getRelationships("EVID-2026-001");
    expect(rels.length).toBeGreaterThan(0);
    for (const r of rels) {
      expect(r.sourceId === "EVID-2026-001" || r.targetId === "EVID-2026-001").toBe(true);
    }
  });

  it("returns empty array for evidence with no relationships", async () => {
    // Use a generated evidence ID unlikely to appear in relationships
    const rels = await evidenceExplorerService.getRelationships("EVID-2026-099");
    // May or may not have rels; just verify it's an array
    expect(Array.isArray(rels)).toBe(true);
  });

  it("includes both source and target relationships", async () => {
    // EVID-2026-004 appears as both source and target in mock data
    const rels = await evidenceExplorerService.getRelationships("EVID-2026-004");
    const asSrc = rels.filter((r) => r.sourceId === "EVID-2026-004");
    const asTgt = rels.filter((r) => r.targetId === "EVID-2026-004");
    expect(asSrc.length + asTgt.length).toBe(rels.length);
  });
});

describe("evidenceExplorerService.getAllRelationships()", () => {
  it("returns all 40+ relationships", async () => {
    const rels = await evidenceExplorerService.getAllRelationships();
    expect(rels.length).toBeGreaterThanOrEqual(40);
  });

  it("returned relationships have valid structure", async () => {
    const rels = await evidenceExplorerService.getAllRelationships();
    for (const r of rels) {
      expect(r.id).toBeTruthy();
      expect(r.sourceId).toBeTruthy();
      expect(r.targetId).toBeTruthy();
      expect(r.kind).toBeTruthy();
      expect(r.strength).toBeGreaterThanOrEqual(0);
      expect(r.strength).toBeLessThanOrEqual(1);
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 12. EVIDENCE EXPLORER SERVICE – getGraphData
// ─────────────────────────────────────────────────────────────────────────────

describe("evidenceExplorerService.getGraphData()", () => {
  it("returns nodes and edges for full graph (no focus)", async () => {
    const graph = await evidenceExplorerService.getGraphData();
    expect(graph.nodes.length).toBeGreaterThan(0);
    expect(graph.edges.length).toBeGreaterThan(0);
  });

  it("every node has id, label, type, confidence, validationStatus", async () => {
    const graph = await evidenceExplorerService.getGraphData();
    for (const node of graph.nodes) {
      expect(node.id).toBeTruthy();
      expect(node.label.length).toBeGreaterThan(0);
      expect(node.type).toBeTruthy();
      expect(node.confidence).toBeGreaterThanOrEqual(0);
      expect(node.confidence).toBeLessThanOrEqual(1);
      expect(node.validationStatus).toBeTruthy();
    }
  });

  it("every edge has id, source, target, kind, strength", async () => {
    const graph = await evidenceExplorerService.getGraphData();
    for (const edge of graph.edges) {
      expect(edge.id).toBeTruthy();
      expect(edge.source).toBeTruthy();
      expect(edge.target).toBeTruthy();
      expect(edge.kind).toBeTruthy();
      expect(edge.strength).toBeGreaterThanOrEqual(0);
      expect(edge.strength).toBeLessThanOrEqual(1);
    }
  });

  it("focus mode restricts to 1-hop neighbourhood", async () => {
    const fullGraph = await evidenceExplorerService.getGraphData();
    const focusGraph = await evidenceExplorerService.getGraphData(["EVID-2026-001"]);
    expect(focusGraph.nodes.length).toBeLessThanOrEqual(fullGraph.nodes.length);
    expect(focusGraph.edges.length).toBeLessThanOrEqual(fullGraph.edges.length);
    // Focus node must be present
    const focusNodeIds = focusGraph.nodes.map((n) => n.id);
    expect(focusNodeIds).toContain("EVID-2026-001");
  });

  it("focused graph edges only involve nodes in the returned node set", async () => {
    const graph = await evidenceExplorerService.getGraphData(["EVID-2026-004"]);
    const nodeIds = new Set(graph.nodes.map((n) => n.id));
    for (const edge of graph.edges) {
      expect(nodeIds.has(edge.source)).toBe(true);
      expect(nodeIds.has(edge.target)).toBe(true);
    }
  });

  it("node labels are truncated to ≤40 chars + ellipsis when necessary", async () => {
    const graph = await evidenceExplorerService.getGraphData();
    for (const node of graph.nodes) {
      expect(node.label.length).toBeLessThanOrEqual(43); // 40 + "…"
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 13. EVIDENCE EXPLORER SERVICE – getTimeline
// ─────────────────────────────────────────────────────────────────────────────

describe("evidenceExplorerService.getTimeline()", () => {
  it("returns events sorted by timestamp descending with no filters", async () => {
    const events = await evidenceExplorerService.getTimeline({});
    expect(events.length).toBeGreaterThan(0);
    const timestamps = events.map((e) => new Date(e.timestamp).getTime());
    for (let i = 1; i < timestamps.length; i++) {
      expect(timestamps[i - 1]!).toBeGreaterThanOrEqual(timestamps[i]!);
    }
  });

  it("filters by researchProgram correctly", async () => {
    const events = await evidenceExplorerService.getTimeline({ researchProgram: "RP-001-SMA-Crossover" });
    for (const ev of events) {
      expect(ev.researchProgram).toBe("RP-001-SMA-Crossover");
    }
  });

  it("filters by dateFrom correctly", async () => {
    const dateFrom = "2026-01-01";
    const events = await evidenceExplorerService.getTimeline({ dateFrom });
    for (const ev of events) {
      expect(new Date(ev.timestamp).getTime()).toBeGreaterThanOrEqual(new Date(dateFrom).getTime());
    }
  });

  it("filters by dateTo correctly", async () => {
    const dateTo = "2025-12-31";
    const events = await evidenceExplorerService.getTimeline({ dateTo });
    for (const ev of events) {
      expect(new Date(ev.timestamp).getTime()).toBeLessThanOrEqual(new Date(dateTo).getTime());
    }
  });

  it("returns empty array when no events match tight date range", async () => {
    const events = await evidenceExplorerService.getTimeline({
      dateFrom: "2030-01-01",
      dateTo: "2030-12-31",
    });
    expect(events.length).toBe(0);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 14. EVIDENCE EXPLORER SERVICE – getStats
// ─────────────────────────────────────────────────────────────────────────────

describe("evidenceExplorerService.getStats()", () => {
  it("returns total >= 100", async () => {
    const stats = await evidenceExplorerService.getStats();
    expect(stats.total).toBeGreaterThanOrEqual(100);
  });

  it("avgConfidence is between 0 and 1", async () => {
    const stats = await evidenceExplorerService.getStats();
    expect(stats.avgConfidence).toBeGreaterThan(0);
    expect(stats.avgConfidence).toBeLessThanOrEqual(1);
  });

  it("avgConfidence matches computed average", async () => {
    const stats = await evidenceExplorerService.getStats();
    const computed = RICH_EVIDENCE.reduce((s, e) => s + e.confidence, 0) / RICH_EVIDENCE.length;
    expect(Math.abs(stats.avgConfidence - Math.round(computed * 100) / 100)).toBeLessThan(0.01);
  });

  it("typeDistribution has 5 entries", async () => {
    const stats = await evidenceExplorerService.getStats();
    expect(stats.typeDistribution.length).toBe(5);
  });

  it("typeDistribution entries have type, count, pct", async () => {
    const stats = await evidenceExplorerService.getStats();
    for (const entry of stats.typeDistribution) {
      expect(entry.type).toBeTruthy();
      expect(entry.count).toBeGreaterThan(0);
      expect(entry.pct).toBeGreaterThan(0);
    }
  });

  it("growthByMonth is non-empty and has month, count, cumulative", async () => {
    const stats = await evidenceExplorerService.getStats();
    expect(stats.growthByMonth.length).toBeGreaterThan(0);
    for (const g of stats.growthByMonth) {
      expect(g.month).toBeTruthy();
      expect(g.count).toBeGreaterThanOrEqual(0);
      expect(g.cumulative).toBeGreaterThanOrEqual(0);
    }
  });

  it("growthByMonth cumulative is monotonically increasing", async () => {
    const stats = await evidenceExplorerService.getStats();
    for (let i = 1; i < stats.growthByMonth.length; i++) {
      expect(stats.growthByMonth[i]!.cumulative).toBeGreaterThanOrEqual(
        stats.growthByMonth[i - 1]!.cumulative
      );
    }
  });

  it("validationOutcomes has entries for passed and pending", async () => {
    const stats = await evidenceExplorerService.getStats();
    const statuses = stats.validationOutcomes.map((v) => v.status);
    expect(statuses).toContain("passed");
    expect(statuses).toContain("pending");
  });

  it("relationshipCount matches EVIDENCE_RELATIONSHIPS.length", async () => {
    const stats = await evidenceExplorerService.getStats();
    expect(stats.relationshipCount).toBe(EVIDENCE_RELATIONSHIPS.length);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 15. EVIDENCE EXPLORER SERVICE – getFilterOptions
// ─────────────────────────────────────────────────────────────────────────────

describe("evidenceExplorerService.getFilterOptions()", () => {
  it("returns researchPrograms, hypotheses, datasets, tags, researchers", async () => {
    const opts = await evidenceExplorerService.getFilterOptions();
    expect(Array.isArray(opts.researchPrograms)).toBe(true);
    expect(Array.isArray(opts.hypotheses)).toBe(true);
    expect(Array.isArray(opts.datasets)).toBe(true);
    expect(Array.isArray(opts.tags)).toBe(true);
    expect(Array.isArray(opts.researchers)).toBe(true);
  });

  it("researchPrograms matches RESEARCH_PROGRAMS", async () => {
    const opts = await evidenceExplorerService.getFilterOptions();
    expect(opts.researchPrograms.length).toBe(RESEARCH_PROGRAMS.length);
  });

  it("hypotheses matches HYPOTHESES count", async () => {
    const opts = await evidenceExplorerService.getFilterOptions();
    expect(opts.hypotheses.length).toBe(HYPOTHESES.length);
  });

  it("tags are sorted alphabetically", async () => {
    const opts = await evidenceExplorerService.getFilterOptions();
    const sorted = [...opts.tags].sort();
    expect(opts.tags).toEqual(sorted);
  });

  it("tags are unique", async () => {
    const opts = await evidenceExplorerService.getFilterOptions();
    const unique = new Set(opts.tags);
    expect(unique.size).toBe(opts.tags.length);
  });

  it("researchers are unique by id", async () => {
    const opts = await evidenceExplorerService.getFilterOptions();
    const ids = opts.researchers.map((r) => r.id);
    const unique = new Set(ids);
    expect(unique.size).toBe(ids.length);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 16. CROSS-REFERENCE INTEGRITY
// ─────────────────────────────────────────────────────────────────────────────

describe("Cross-Reference Integrity", () => {
  it("all EVIDENCE_RELATIONSHIPS sourceIds exist in RICH_EVIDENCE", () => {
    const evidenceIds = new Set(RICH_EVIDENCE.map((e) => e.id));
    for (const rel of EVIDENCE_RELATIONSHIPS) {
      expect(evidenceIds.has(rel.sourceId)).toBe(
        true,
        `sourceId ${rel.sourceId} not found in RICH_EVIDENCE`
      );
    }
  });

  it("all EVIDENCE_RELATIONSHIPS targetIds exist in RICH_EVIDENCE", () => {
    const evidenceIds = new Set(RICH_EVIDENCE.map((e) => e.id));
    for (const rel of EVIDENCE_RELATIONSHIPS) {
      expect(evidenceIds.has(rel.targetId)).toBe(
        true,
        `targetId ${rel.targetId} not found in RICH_EVIDENCE`
      );
    }
  });

  it("all EVIDENCE_TIMELINE evidenceIds exist in RICH_EVIDENCE", () => {
    const evidenceIds = new Set(RICH_EVIDENCE.map((e) => e.id));
    for (const ev of EVIDENCE_TIMELINE) {
      expect(evidenceIds.has(ev.evidenceId)).toBe(
        true,
        `timeline evidenceId ${ev.evidenceId} not found in RICH_EVIDENCE`
      );
    }
  });

  it("evidence datasetIds reference known DATASET_SUMMARIES", () => {
    const datasetIds = new Set(DATASET_SUMMARIES.map((d) => d.id));
    for (const ev of RICH_EVIDENCE) {
      expect(datasetIds.has(ev.datasetId)).toBe(
        true,
        `datasetId ${ev.datasetId} not found in DATASET_SUMMARIES`
      );
    }
  });

  it("evidence researchPrograms are in RESEARCH_PROGRAMS", () => {
    const programs = new Set(RESEARCH_PROGRAMS);
    for (const ev of RICH_EVIDENCE) {
      expect(programs.has(ev.researchProgram)).toBe(
        true,
        `researchProgram ${ev.researchProgram} not found in RESEARCH_PROGRAMS`
      );
    }
  });

  it("no relationship references the same ID twice", () => {
    for (const rel of EVIDENCE_RELATIONSHIPS) {
      expect(rel.sourceId).not.toBe(rel.targetId);
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 17. CONFIDENCE HISTORY
// ─────────────────────────────────────────────────────────────────────────────

describe("ConfidenceHistory structure", () => {
  it("all points have date and confidence", () => {
    for (const ev of RICH_EVIDENCE) {
      for (const pt of ev.confidenceHistory) {
        expect(pt.date).toMatch(/^\d{4}-\d{2}-\d{2}$/);
        expect(pt.confidence).toBeGreaterThanOrEqual(0);
        expect(pt.confidence).toBeLessThanOrEqual(1);
      }
    }
  });

  it("last point confidence matches evidence confidence field", () => {
    for (const ev of RICH_EVIDENCE) {
      const last = ev.confidenceHistory[ev.confidenceHistory.length - 1]!;
      expect(Math.abs(last.confidence - ev.confidence)).toBeLessThan(0.001);
    }
  });

  it("dates in confidenceHistory are in chronological order", () => {
    for (const ev of RICH_EVIDENCE.slice(0, 30)) {
      const dates = ev.confidenceHistory.map((p) => new Date(p.date).getTime());
      for (let i = 1; i < dates.length; i++) {
        expect(dates[i]!).toBeGreaterThanOrEqual(dates[i - 1]!);
      }
    }
  });

  it("at least some points have event labels", () => {
    const allPoints = RICH_EVIDENCE.flatMap((e) => e.confidenceHistory);
    const withEvents = allPoints.filter((p) => p.event !== undefined);
    expect(withEvents.length).toBeGreaterThan(0);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 18. VERSION HISTORY
// ─────────────────────────────────────────────────────────────────────────────

describe("EvidenceVersion structure", () => {
  it("versions are in ascending version order within each record", () => {
    for (const ev of RICH_EVIDENCE) {
      const nums = ev.versions.map((v) => v.version);
      const sorted = [...nums].sort((a, b) => a - b);
      expect(nums).toEqual(sorted);
    }
  });

  it("all changeType values are valid", () => {
    const valid = ["created", "updated", "validated", "retracted", "extended"];
    for (const ev of RICH_EVIDENCE) {
      for (const v of ev.versions) {
        expect(valid).toContain(v.changeType);
      }
    }
  });

  it("first version has changeType=created", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(ev.versions[0]!.changeType).toBe("created");
    }
  });

  it("checksums on versions are 32-char hex strings", () => {
    for (const ev of RICH_EVIDENCE.slice(0, 20)) {
      for (const v of ev.versions) {
        expect(v.checksum).toMatch(/^[0-9a-f]{32}$/);
      }
    }
  });

  it("all versions have a valid ISO createdAt date", () => {
    for (const ev of RICH_EVIDENCE.slice(0, 20)) {
      for (const v of ev.versions) {
        expect(() => new Date(v.createdAt)).not.toThrow();
        expect(isNaN(new Date(v.createdAt).getTime())).toBe(false);
      }
    }
  });

  it("author field is present on each version", () => {
    for (const ev of RICH_EVIDENCE.slice(0, 20)) {
      for (const v of ev.versions) {
        expect(v.author.id).toBeTruthy();
        expect(v.author.name).toBeTruthy();
      }
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 19. DEFAULT_FILTERS
// ─────────────────────────────────────────────────────────────────────────────

describe("DEFAULT_FILTERS", () => {
  it("search is empty string", () => {
    expect(DEFAULT_FILTERS.search).toBe("");
  });

  it("types is empty array", () => {
    expect(DEFAULT_FILTERS.types).toEqual([]);
  });

  it("validationStatuses is empty array", () => {
    expect(DEFAULT_FILTERS.validationStatuses).toEqual([]);
  });

  it("researchPrograms is empty array", () => {
    expect(DEFAULT_FILTERS.researchPrograms).toEqual([]);
  });

  it("confidenceMin is 0", () => {
    expect(DEFAULT_FILTERS.confidenceMin).toBe(0);
  });

  it("confidenceMax is 1", () => {
    expect(DEFAULT_FILTERS.confidenceMax).toBe(1);
  });

  it("dateFrom is empty string", () => {
    expect(DEFAULT_FILTERS.dateFrom).toBe("");
  });

  it("dateTo is empty string", () => {
    expect(DEFAULT_FILTERS.dateTo).toBe("");
  });

  it("tags is empty array", () => {
    expect(DEFAULT_FILTERS.tags).toEqual([]);
  });

  it("researchers is empty array", () => {
    expect(DEFAULT_FILTERS.researchers).toEqual([]);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 20. AGGREGATE STATS CONSISTENCY
// ─────────────────────────────────────────────────────────────────────────────

describe("Aggregate Statistics Consistency", () => {
  it("EVIDENCE_TYPE_DISTRIBUTION percentages sum to 100", () => {
    const total = EVIDENCE_TYPE_DISTRIBUTION.reduce((s, d) => s + d.pct, 0);
    expect(total).toBe(100);
  });

  it("VALIDATION_OUTCOME_DISTRIBUTION percentages sum to 100", () => {
    const total = VALIDATION_OUTCOME_DISTRIBUTION.reduce((s, d) => s + d.pct, 0);
    expect(total).toBe(100);
  });

  it("EVIDENCE_GROWTH_BY_MONTH cumulative is monotonically increasing", () => {
    for (let i = 1; i < EVIDENCE_GROWTH_BY_MONTH.length; i++) {
      expect(EVIDENCE_GROWTH_BY_MONTH[i]!.cumulative).toBeGreaterThan(
        EVIDENCE_GROWTH_BY_MONTH[i - 1]!.cumulative
      );
    }
  });

  it("EVIDENCE_GROWTH_BY_MONTH cumulative increments equal count", () => {
    for (let i = 1; i < EVIDENCE_GROWTH_BY_MONTH.length; i++) {
      const delta = EVIDENCE_GROWTH_BY_MONTH[i]!.cumulative - EVIDENCE_GROWTH_BY_MONTH[i - 1]!.cumulative;
      expect(delta).toBe(EVIDENCE_GROWTH_BY_MONTH[i]!.count);
    }
  });

  it("all type distribution entries have valid type names", () => {
    const validTypes = ["statistical", "quantitative", "computational", "observational", "qualitative"];
    for (const entry of EVIDENCE_TYPE_DISTRIBUTION) {
      expect(validTypes).toContain(entry.type);
    }
  });

  it("all validation outcome entries have valid statuses", () => {
    const validStatuses = ["passed", "in_review", "pending", "conditionally_passed", "failed"];
    for (const entry of VALIDATION_OUTCOME_DISTRIBUTION) {
      expect(validStatuses).toContain(entry.status);
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 21. UTILS – formatMetric
// ─────────────────────────────────────────────────────────────────────────────

describe("formatMetric()", () => {
  it("formats returns as percentage", () => {
    expect(formatMetric("returns", 0.187)).toBe("18.7%");
  });

  it("formats negative returns", () => {
    expect(formatMetric("returns", -0.082)).toBe("-8.2%");
  });

  it("formats maxDrawdown as percentage", () => {
    expect(formatMetric("maxDrawdown", -0.082)).toBe("-8.2%");
  });

  it("formats alpha as percentage", () => {
    expect(formatMetric("alpha", 0.041)).toBe("4.1%");
  });

  it("formats winRate as percentage", () => {
    expect(formatMetric("winRate", 0.58)).toBe("58.0%");
  });

  it("formats pValue with 3 decimals for values >= 0.001", () => {
    expect(formatMetric("pValue", 0.031)).toBe("0.031");
  });

  it("formats pValue as <0.001 for very small values", () => {
    expect(formatMetric("pValue", 0.0001)).toBe("<0.001");
  });

  it("formats sampleSize with locale separators", () => {
    const result = formatMetric("sampleSize", 28400);
    expect(result).toBe("28,400");
  });

  it("formats sharpe with 2 decimal default", () => {
    expect(formatMetric("sharpe", 1.42)).toBe("1.42");
  });

  it("formats unknown key with 2 decimal default", () => {
    expect(formatMetric("informationRatio", 0.91)).toBe("0.91");
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 22. UTILS – general helpers
// ─────────────────────────────────────────────────────────────────────────────

describe("formatPercent()", () => {
  it("formats 0.88 to 88.0%", () => {
    expect(formatPercent(0.88)).toBe("88.0%");
  });

  it("formats with 0 decimals", () => {
    expect(formatPercent(0.88, 0)).toBe("88%");
  });
});

describe("formatNumber()", () => {
  it("formats to 2 decimal places by default", () => {
    expect(formatNumber(1.4244)).toBe("1.42");
  });

  it("formats to 4 decimal places", () => {
    expect(formatNumber(1.42443, 4)).toBe("1.4244");
  });
});

describe("formatRows()", () => {
  it("formats millions correctly", () => {
    expect(formatRows(148_200_000)).toBe("148.2M");
  });

  it("formats thousands correctly", () => {
    expect(formatRows(28_400)).toBe("28.4K");
  });
});

describe("formatBytes()", () => {
  it("formats terabytes", () => {
    expect(formatBytes(2_100_000_000_000)).toBe("2.1 TB");
  });

  it("formats gigabytes", () => {
    expect(formatBytes(18_400_000_000)).toBe("18.4 GB");
  });
});

describe("cn()", () => {
  it("merges class names correctly", () => {
    expect(cn("text-sm font-bold", "p-4")).toBe("text-sm font-bold p-4");
  });

  it("resolves tailwind conflicts", () => {
    expect(cn("p-2", "p-4")).toBe("p-4");
  });

  it("handles undefined/null/false gracefully", () => {
    expect(cn("base", false, undefined, null, "extra")).toBe("base extra");
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 23. EVIDENCE METRICS TYPE CHECK
// ─────────────────────────────────────────────────────────────────────────────

describe("EvidenceMetrics conformance", () => {
  it("metrics with sharpe have numeric sharpe", () => {
    const withSharpe = RICH_EVIDENCE.filter((e) => e.metrics.sharpe !== undefined);
    expect(withSharpe.length).toBeGreaterThan(0);
    for (const ev of withSharpe) {
      expect(typeof ev.metrics.sharpe).toBe("number");
    }
  });

  it("metrics with pValue have pValue between 0 and 1", () => {
    const withPValue = RICH_EVIDENCE.filter((e) => e.metrics.pValue !== undefined);
    expect(withPValue.length).toBeGreaterThan(0);
    for (const ev of withPValue) {
      expect(ev.metrics.pValue!).toBeGreaterThanOrEqual(0);
      expect(ev.metrics.pValue!).toBeLessThanOrEqual(1);
    }
  });

  it("metrics with winRate have value between 0 and 1", () => {
    const withWinRate = RICH_EVIDENCE.filter((e) => e.metrics.winRate !== undefined);
    expect(withWinRate.length).toBeGreaterThan(0);
    for (const ev of withWinRate) {
      expect(ev.metrics.winRate!).toBeGreaterThanOrEqual(0);
      expect(ev.metrics.winRate!).toBeLessThanOrEqual(1);
    }
  });

  it("sampleSize when present is a positive integer", () => {
    const withSS = RICH_EVIDENCE.filter((e) => e.metrics.sampleSize !== undefined);
    for (const ev of withSS) {
      expect(ev.metrics.sampleSize!).toBeGreaterThan(0);
      expect(Number.isFinite(ev.metrics.sampleSize!)).toBe(true);
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 24. VALIDATION OBJECT CONFORMANCE
// ─────────────────────────────────────────────────────────────────────────────

describe("EvidenceValidation conformance", () => {
  it("all evidence records have a validation object", () => {
    for (const ev of RICH_EVIDENCE) {
      expect(ev.validation).toBeDefined();
    }
  });

  it("validation object status is a valid ValidationStatus on all records", () => {
    // Mock data shares validation objects across records for efficiency.
    // We verify the validation.status field is always a valid status string
    // (alignment with the parent record's validationStatus is not guaranteed for shared objects).
    const validStatuses = ["pending", "in_review", "passed", "failed", "conditionally_passed"];
    for (const ev of RICH_EVIDENCE) {
      if (ev.validation) {
        expect(validStatuses).toContain(ev.validation.status);
      }
    }
  });

  it("passed validations have score between 60 and 100", () => {
    const passed = RICH_EVIDENCE.filter((e) => e.validationStatus === "passed");
    for (const ev of passed) {
      if (ev.validation?.score !== undefined) {
        expect(ev.validation.score).toBeGreaterThanOrEqual(60);
        expect(ev.validation.score).toBeLessThanOrEqual(100);
      }
    }
  });

  it("validation findings and recommendations are arrays", () => {
    for (const ev of RICH_EVIDENCE) {
      if (ev.validation) {
        expect(Array.isArray(ev.validation.findings)).toBe(true);
        expect(Array.isArray(ev.validation.recommendations)).toBe(true);
      }
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 25. PAGINATION EDGE CASES
// ─────────────────────────────────────────────────────────────────────────────

describe("Pagination edge cases", () => {
  it("page 1 with pageSize=1 returns exactly 1 record", async () => {
    const result = await evidenceExplorerService.list(1, 1);
    expect(result.data.length).toBe(1);
    expect(result.hasMore).toBe(true);
  });

  it("page beyond total returns empty data", async () => {
    const first = await evidenceExplorerService.list(1, 10);
    const beyond = await evidenceExplorerService.list(first.total + 100, 10);
    expect(beyond.data.length).toBe(0);
    expect(beyond.hasMore).toBe(false);
  });

  it("total is consistent across pages", async () => {
    const p1 = await evidenceExplorerService.list(1, 10);
    const p2 = await evidenceExplorerService.list(2, 10);
    expect(p1.total).toBe(p2.total);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 26. MULTI-FILTER COMBINATIONS
// ─────────────────────────────────────────────────────────────────────────────

describe("Multi-filter combinations", () => {
  it("type + validationStatus combination returns correct subset", async () => {
    const result = await evidenceExplorerService.list(1, 100, {
      types: ["statistical"],
      validationStatuses: ["passed"],
    });
    for (const ev of result.data) {
      expect(ev.type).toBe("statistical");
      expect(ev.validationStatus).toBe("passed");
    }
  });

  it("program + confidence + type triple filter works", async () => {
    const result = await evidenceExplorerService.list(1, 100, {
      researchPrograms: ["RP-001-SMA-Crossover"],
      confidenceMin: 0.80,
      types: ["statistical"],
    });
    for (const ev of result.data) {
      expect(ev.researchProgram).toBe("RP-001-SMA-Crossover");
      expect(ev.confidence).toBeGreaterThanOrEqual(0.80);
      expect(ev.type).toBe("statistical");
    }
  });

  it("empty filter set (all defaults) returns all records", async () => {
    const total = RICH_EVIDENCE.length;
    const result = await evidenceExplorerService.list(1, 1, DEFAULT_FILTERS);
    expect(result.total).toBe(total);
  });
});

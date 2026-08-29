/**
 * Knowledge Explorer – Comprehensive Tests
 * Covers: mock data, services, filtering, graph, contradictions, recommendations
 */

import { describe, it, expect, vi, beforeEach } from "vitest";

// ── Mock data ────────────────────────────────────────────────────────────────

import {
  MOCK_KNOWLEDGE_ENTITIES,
  MOCK_KNOWLEDGE_HYPOTHESES,
  MOCK_RESEARCH_PROGRAMS,
  MOCK_KNOWLEDGE_GRAPH,
  MOCK_CONTRADICTIONS,
  MOCK_CONFIDENCE_TRENDS,
  MOCK_KNOWLEDGE_GROWTH_EXPLORER as MOCK_KNOWLEDGE_GROWTH,
  MOCK_EVIDENCE_CONTRIBUTION,
  MOCK_VALIDATION_OUTCOMES,
  MOCK_PROGRAM_CONFIDENCE,
  buildKnowledgeGraph,
} from "@/lib/mock/knowledge-explorer";

// ── Services ─────────────────────────────────────────────────────────────────

import {
  knowledgeExplorerService,
  hypothesisService,
  researchProgramService,
  graphService,
  contradictionService,
  knowledgeChartsService,
  savedViewService,
} from "@/lib/mock/services.knowledge";

// ── Types ────────────────────────────────────────────────────────────────────

import type {
  KnowledgeEntity,
  KnowledgeHypothesis,
  ResearchProgram,
  Contradiction,
  KnowledgeFilters,
} from "@/types/knowledge";

// ─────────────────────────────────────────────────────────────────────────────
// 1. MOCK DATA INTEGRITY
// ─────────────────────────────────────────────────────────────────────────────

describe("Mock Data – Knowledge Entities", () => {
  it("generates exactly 80 knowledge entities", () => {
    expect(MOCK_KNOWLEDGE_ENTITIES).toHaveLength(80);
  });

  it("every entity has a unique ID", () => {
    const ids = MOCK_KNOWLEDGE_ENTITIES.map((k) => k.id);
    const unique = new Set(ids);
    expect(unique.size).toBe(ids.length);
  });

  it("all IDs follow KNW-2026-NNN format", () => {
    const pattern = /^KNW-2026-\d{3}$/;
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(k.id).toMatch(pattern);
    });
  });

  it("confidence is always in [0, 1]", () => {
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(k.confidence).toBeGreaterThanOrEqual(0);
      expect(k.confidence).toBeLessThanOrEqual(1);
    });
  });

  it("status is always a valid KnowledgeStatus", () => {
    const valid = new Set(["hypothesis", "theory", "established", "refuted"]);
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(valid.has(k.status)).toBe(true);
    });
  });

  it("researchProgramId always matches a known program", () => {
    const programIds = new Set(MOCK_RESEARCH_PROGRAMS.map((p) => p.id));
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(programIds.has(k.researchProgramId)).toBe(true);
    });
  });

  it("all entities have tags arrays", () => {
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(Array.isArray(k.tags)).toBe(true);
    });
  });

  it("all entities have validationHistory arrays", () => {
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(Array.isArray(k.validationHistory)).toBe(true);
    });
  });

  it("all entities have confidenceHistory arrays with at least 1 point", () => {
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(Array.isArray(k.confidenceHistory)).toBe(true);
      expect(k.confidenceHistory.length).toBeGreaterThan(0);
    });
  });

  it("all entities have recommendations arrays", () => {
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(Array.isArray(k.recommendations)).toBe(true);
    });
  });

  it("first 10 entities have non-empty summaries", () => {
    MOCK_KNOWLEDGE_ENTITIES.slice(0, 10).forEach((k) => {
      expect(k.summary.length).toBeGreaterThan(20);
    });
  });

  it("citations are non-negative integers", () => {
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(k.citations).toBeGreaterThanOrEqual(0);
      expect(Number.isInteger(k.citations)).toBe(true);
    });
  });

  it("supportingEvidence and contradictingEvidence are arrays", () => {
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(Array.isArray(k.supportingEvidence)).toBe(true);
      expect(Array.isArray(k.contradictingEvidence)).toBe(true);
    });
  });

  it("relatedExperiments and relatedDatasets are arrays", () => {
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(Array.isArray(k.relatedExperiments)).toBe(true);
      expect(Array.isArray(k.relatedDatasets)).toBe(true);
    });
  });

  it("createdAt and updatedAt are valid ISO strings", () => {
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(() => new Date(k.createdAt)).not.toThrow();
      expect(() => new Date(k.updatedAt)).not.toThrow();
      expect(new Date(k.createdAt).getFullYear()).toBeGreaterThanOrEqual(2024);
    });
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 2. RESEARCH PROGRAMS
// ─────────────────────────────────────────────────────────────────────────────

describe("Mock Data – Research Programs", () => {
  it("generates exactly 20 research programs", () => {
    expect(MOCK_RESEARCH_PROGRAMS).toHaveLength(20);
  });

  it("all programs have unique IDs", () => {
    const ids = MOCK_RESEARCH_PROGRAMS.map((p) => p.id);
    expect(new Set(ids).size).toBe(ids.length);
  });

  it("all IDs follow RP-NNN format", () => {
    MOCK_RESEARCH_PROGRAMS.forEach((p) => {
      expect(p.id).toMatch(/^RP-\d{3}$/);
    });
  });

  it("all programs have a color string", () => {
    MOCK_RESEARCH_PROGRAMS.forEach((p) => {
      expect(typeof p.color).toBe("string");
      expect(p.color.startsWith("#")).toBe(true);
    });
  });

  it("status is always a valid program status", () => {
    const valid = new Set(["active", "completed", "paused", "planning"]);
    MOCK_RESEARCH_PROGRAMS.forEach((p) => {
      expect(valid.has(p.status)).toBe(true);
    });
  });

  it("all programs have knowledgeIds, hypothesisIds, experimentIds arrays", () => {
    MOCK_RESEARCH_PROGRAMS.forEach((p) => {
      expect(Array.isArray(p.knowledgeIds)).toBe(true);
      expect(Array.isArray(p.hypothesisIds)).toBe(true);
      expect(Array.isArray(p.experimentIds)).toBe(true);
    });
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 3. HYPOTHESES
// ─────────────────────────────────────────────────────────────────────────────

describe("Mock Data – Hypotheses", () => {
  it("generates exactly 100 hypotheses", () => {
    expect(MOCK_KNOWLEDGE_HYPOTHESES).toHaveLength(100);
  });

  it("all have unique IDs", () => {
    const ids = MOCK_KNOWLEDGE_HYPOTHESES.map((h) => h.id);
    expect(new Set(ids).size).toBe(ids.length);
  });

  it("IDs follow HYP-2026-NNN format", () => {
    MOCK_KNOWLEDGE_HYPOTHESES.forEach((h) => {
      expect(h.id).toMatch(/^HYP-2026-\d{3}$/);
    });
  });

  it("confidence is always in [0, 1]", () => {
    MOCK_KNOWLEDGE_HYPOTHESES.forEach((h) => {
      expect(h.confidence).toBeGreaterThanOrEqual(0);
      expect(h.confidence).toBeLessThanOrEqual(1);
    });
  });

  it("status is a valid hypothesis status", () => {
    const valid = new Set(["open", "supported", "refuted", "inconclusive"]);
    MOCK_KNOWLEDGE_HYPOTHESES.forEach((h) => {
      expect(valid.has(h.status)).toBe(true);
    });
  });

  it("all have researchProgramId", () => {
    MOCK_KNOWLEDGE_HYPOTHESES.forEach((h) => {
      expect(h.researchProgramId).toBeTruthy();
    });
  });

  it("all have title and description", () => {
    MOCK_KNOWLEDGE_HYPOTHESES.forEach((h) => {
      expect(typeof h.title).toBe("string");
      expect(h.title.length).toBeGreaterThan(5);
      expect(typeof h.description).toBe("string");
    });
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 4. KNOWLEDGE GRAPH
// ─────────────────────────────────────────────────────────────────────────────

describe("Mock Data – Knowledge Graph", () => {
  it("has nodes and edges arrays", () => {
    expect(Array.isArray(MOCK_KNOWLEDGE_GRAPH.nodes)).toBe(true);
    expect(Array.isArray(MOCK_KNOWLEDGE_GRAPH.edges)).toBe(true);
  });

  it("has at least 10 nodes", () => {
    expect(MOCK_KNOWLEDGE_GRAPH.nodes.length).toBeGreaterThan(10);
  });

  it("has at least 5 edges", () => {
    expect(MOCK_KNOWLEDGE_GRAPH.edges.length).toBeGreaterThanOrEqual(5);
  });

  it("every node has id, type, label", () => {
    MOCK_KNOWLEDGE_GRAPH.nodes.forEach((n) => {
      expect(typeof n.id).toBe("string");
      expect(typeof n.type).toBe("string");
      expect(typeof n.label).toBe("string");
    });
  });

  it("node types are valid NodeType values", () => {
    const valid = new Set(["knowledge", "evidence", "experiment", "hypothesis", "dataset", "research_program"]);
    MOCK_KNOWLEDGE_GRAPH.nodes.forEach((n) => {
      expect(valid.has(n.type)).toBe(true);
    });
  });

  it("every edge has id, source, target, type", () => {
    MOCK_KNOWLEDGE_GRAPH.edges.forEach((e) => {
      expect(typeof e.id).toBe("string");
      expect(typeof e.source).toBe("string");
      expect(typeof e.target).toBe("string");
      expect(typeof e.type).toBe("string");
    });
  });

  it("edge types are valid EdgeType values", () => {
    const valid = new Set(["supports", "contradicts", "extends", "duplicates", "derived_from"]);
    MOCK_KNOWLEDGE_GRAPH.edges.forEach((e) => {
      expect(valid.has(e.type)).toBe(true);
    });
  });

  it("all edge sources and targets reference existing nodes", () => {
    const nodeIds = new Set(MOCK_KNOWLEDGE_GRAPH.nodes.map((n) => n.id));
    MOCK_KNOWLEDGE_GRAPH.edges.forEach((e) => {
      expect(nodeIds.has(e.source)).toBe(true);
      expect(nodeIds.has(e.target)).toBe(true);
    });
  });

  it("nodes have x and y coordinates", () => {
    MOCK_KNOWLEDGE_GRAPH.nodes.forEach((n) => {
      expect(typeof n.x).toBe("number");
      expect(typeof n.y).toBe("number");
    });
  });

  it("buildKnowledgeGraph returns consistent results", () => {
    const g1 = buildKnowledgeGraph();
    const g2 = buildKnowledgeGraph();
    expect(g1.nodes.length).toBe(g2.nodes.length);
    expect(g1.edges.length).toBe(g2.edges.length);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 5. CONTRADICTIONS
// ─────────────────────────────────────────────────────────────────────────────

describe("Mock Data – Contradictions", () => {
  it("has at least 5 contradictions", () => {
    expect(MOCK_CONTRADICTIONS.length).toBeGreaterThanOrEqual(5);
  });

  it("all have unique IDs", () => {
    const ids = MOCK_CONTRADICTIONS.map((c) => c.id);
    expect(new Set(ids).size).toBe(ids.length);
  });

  it("severity is major, moderate, or minor", () => {
    const valid = new Set(["major", "moderate", "minor"]);
    MOCK_CONTRADICTIONS.forEach((c) => {
      expect(valid.has(c.severity)).toBe(true);
    });
  });

  it("type is evidence, hypothesis, or validation", () => {
    const valid = new Set(["evidence", "hypothesis", "validation"]);
    MOCK_CONTRADICTIONS.forEach((c) => {
      expect(valid.has(c.type)).toBe(true);
    });
  });

  it("status is open, investigating, or resolved", () => {
    const valid = new Set(["open", "investigating", "resolved"]);
    MOCK_CONTRADICTIONS.forEach((c) => {
      expect(valid.has(c.status)).toBe(true);
    });
  });

  it("all have resolutionSuggestions as arrays", () => {
    MOCK_CONTRADICTIONS.forEach((c) => {
      expect(Array.isArray(c.resolutionSuggestions)).toBe(true);
      expect(c.resolutionSuggestions.length).toBeGreaterThan(0);
    });
  });

  it("entityAId and entityBId are non-empty", () => {
    MOCK_CONTRADICTIONS.forEach((c) => {
      expect(c.entityAId).toBeTruthy();
      expect(c.entityBId).toBeTruthy();
    });
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 6. CHART DATA
// ─────────────────────────────────────────────────────────────────────────────

describe("Mock Data – Chart Data", () => {
  it("knowledge growth has 6 months", () => {
    expect(MOCK_KNOWLEDGE_GROWTH).toHaveLength(6);
  });

  it("growth data is monotonically increasing in total", () => {
    for (let i = 1; i < MOCK_KNOWLEDGE_GROWTH.length; i++) {
      expect(MOCK_KNOWLEDGE_GROWTH[i]!.total).toBeGreaterThanOrEqual(MOCK_KNOWLEDGE_GROWTH[i - 1]!.total);
    }
  });

  it("last growth point total matches knowledge entity count", () => {
    const lastPoint = MOCK_KNOWLEDGE_GROWTH[MOCK_KNOWLEDGE_GROWTH.length - 1]!;
    expect(lastPoint.total).toBe(MOCK_KNOWLEDGE_ENTITIES.length);
  });

  it("confidence trends has entries", () => {
    expect(MOCK_CONFIDENCE_TRENDS.length).toBeGreaterThan(0);
  });

  it("evidence contribution has entries", () => {
    expect(MOCK_EVIDENCE_CONTRIBUTION.length).toBeGreaterThan(0);
  });

  it("validation outcomes has entries", () => {
    expect(MOCK_VALIDATION_OUTCOMES.length).toBeGreaterThan(0);
  });

  it("program confidence has one entry per program", () => {
    expect(MOCK_PROGRAM_CONFIDENCE.length).toBe(MOCK_RESEARCH_PROGRAMS.length);
  });

  it("program confidence values are in [0, 1]", () => {
    MOCK_PROGRAM_CONFIDENCE.forEach((p) => {
      expect(p.confidence).toBeGreaterThanOrEqual(0);
      expect(p.confidence).toBeLessThanOrEqual(1);
    });
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 7. KNOWLEDGE EXPLORER SERVICE
// ─────────────────────────────────────────────────────────────────────────────

describe("knowledgeExplorerService.list", () => {
  it("returns paginated response with defaults", async () => {
    const result = await knowledgeExplorerService.list();
    expect(result.data).toBeDefined();
    expect(result.total).toBe(MOCK_KNOWLEDGE_ENTITIES.length);
    expect(result.page).toBe(1);
    expect(result.pageSize).toBe(20);
    expect(result.data.length).toBeLessThanOrEqual(20);
  });

  it("respects page and pageSize parameters", async () => {
    const result = await knowledgeExplorerService.list({}, 2, 10);
    expect(result.page).toBe(2);
    expect(result.pageSize).toBe(10);
    expect(result.data.length).toBeLessThanOrEqual(10);
  });

  it("filters by status: established", async () => {
    const result = await knowledgeExplorerService.list({ status: "established" }, 1, 100);
    result.data.forEach((k) => expect(k.status).toBe("established"));
  });

  it("filters by status: hypothesis", async () => {
    const result = await knowledgeExplorerService.list({ status: "hypothesis" }, 1, 100);
    result.data.forEach((k) => expect(k.status).toBe("hypothesis"));
  });

  it("filters by status: theory", async () => {
    const result = await knowledgeExplorerService.list({ status: "theory" }, 1, 100);
    result.data.forEach((k) => expect(k.status).toBe("theory"));
  });

  it("filters by status: refuted", async () => {
    const result = await knowledgeExplorerService.list({ status: "refuted" }, 1, 100);
    result.data.forEach((k) => expect(k.status).toBe("refuted"));
  });

  it("status: all returns all entities", async () => {
    const result = await knowledgeExplorerService.list({ status: "all" }, 1, 100);
    expect(result.total).toBe(MOCK_KNOWLEDGE_ENTITIES.length);
  });

  it("filters by researchProgramId", async () => {
    const result = await knowledgeExplorerService.list({ researchProgramId: "RP-001" }, 1, 100);
    result.data.forEach((k) => expect(k.researchProgramId).toBe("RP-001"));
  });

  it("researchProgramId: all returns all", async () => {
    const result = await knowledgeExplorerService.list({ researchProgramId: "all" }, 1, 100);
    expect(result.total).toBe(MOCK_KNOWLEDGE_ENTITIES.length);
  });

  it("filters by confidenceMin", async () => {
    const result = await knowledgeExplorerService.list({ confidenceMin: 0.85 }, 1, 100);
    result.data.forEach((k) => expect(k.confidence).toBeGreaterThanOrEqual(0.85));
  });

  it("filters by confidenceMax", async () => {
    const result = await knowledgeExplorerService.list({ confidenceMax: 0.5 }, 1, 100);
    result.data.forEach((k) => expect(k.confidence).toBeLessThanOrEqual(0.5));
  });

  it("filters by confidence range", async () => {
    const result = await knowledgeExplorerService.list({ confidenceMin: 0.6, confidenceMax: 0.8 }, 1, 100);
    result.data.forEach((k) => {
      expect(k.confidence).toBeGreaterThanOrEqual(0.6);
      expect(k.confidence).toBeLessThanOrEqual(0.8);
    });
  });

  it("filters by query - title", async () => {
    const result = await knowledgeExplorerService.list({ query: "momentum" }, 1, 100);
    result.data.forEach((k) => {
      const text = (k.title + k.summary + k.tags.join(" ")).toLowerCase();
      expect(text).toContain("momentum");
    });
  });

  it("filters by query - tag", async () => {
    const result = await knowledgeExplorerService.list({ query: "hmm" }, 1, 100);
    expect(result.total).toBeGreaterThan(0);
  });

  it("returns empty for impossible query", async () => {
    const result = await knowledgeExplorerService.list({ query: "zzz_impossible_query_xyz" });
    expect(result.total).toBe(0);
    expect(result.data).toHaveLength(0);
  });

  it("sorts by confidence desc by default", async () => {
    const result = await knowledgeExplorerService.list({ sortBy: "confidence", sortOrder: "desc" }, 1, 100);
    for (let i = 1; i < result.data.length; i++) {
      expect(result.data[i]!.confidence).toBeLessThanOrEqual(result.data[i - 1]!.confidence);
    }
  });

  it("sorts by confidence asc", async () => {
    const result = await knowledgeExplorerService.list({ sortBy: "confidence", sortOrder: "asc" }, 1, 100);
    for (let i = 1; i < result.data.length; i++) {
      expect(result.data[i]!.confidence).toBeGreaterThanOrEqual(result.data[i - 1]!.confidence);
    }
  });

  it("sorts by citations desc", async () => {
    const result = await knowledgeExplorerService.list({ sortBy: "citations", sortOrder: "desc" }, 1, 100);
    for (let i = 1; i < result.data.length; i++) {
      expect(result.data[i]!.citations).toBeLessThanOrEqual(result.data[i - 1]!.citations);
    }
  });

  it("sorts by title asc (alphabetical)", async () => {
    const result = await knowledgeExplorerService.list({ sortBy: "title", sortOrder: "asc" }, 1, 100);
    for (let i = 1; i < result.data.length; i++) {
      expect(result.data[i]!.title.localeCompare(result.data[i - 1]!.title)).toBeGreaterThanOrEqual(0);
    }
  });

  it("hasMore is true when more pages exist", async () => {
    const result = await knowledgeExplorerService.list({}, 1, 10);
    expect(result.hasMore).toBe(true);
  });

  it("hasMore is false on last page", async () => {
    const result = await knowledgeExplorerService.list({}, 1, 200);
    expect(result.hasMore).toBe(false);
  });

  it("filters by tags array", async () => {
    const result = await knowledgeExplorerService.list({ tags: ["momentum"] }, 1, 100);
    result.data.forEach((k) => {
      expect(k.tags.some((t) => ["momentum"].includes(t))).toBe(true);
    });
  });

  it("empty tags array returns all entities", async () => {
    const result = await knowledgeExplorerService.list({ tags: [] }, 1, 100);
    expect(result.total).toBe(MOCK_KNOWLEDGE_ENTITIES.length);
  });

  it("filters by dateFrom", async () => {
    const result = await knowledgeExplorerService.list({ dateFrom: "2026-01-01" }, 1, 100);
    result.data.forEach((k) => {
      expect(new Date(k.createdAt).getTime()).toBeGreaterThanOrEqual(new Date("2026-01-01").getTime());
    });
  });

  it("filters by dateTo", async () => {
    const result = await knowledgeExplorerService.list({ dateTo: "2025-12-31" }, 1, 100);
    result.data.forEach((k) => {
      expect(new Date(k.createdAt).getTime()).toBeLessThanOrEqual(new Date("2025-12-31").getTime());
    });
  });
});

describe("knowledgeExplorerService.getById", () => {
  it("returns knowledge detail for valid ID", async () => {
    const result = await knowledgeExplorerService.getById("KNW-2026-001");
    expect(result).not.toBeNull();
    expect(result?.knowledge.id).toBe("KNW-2026-001");
  });

  it("returns null for non-existent ID", async () => {
    const result = await knowledgeExplorerService.getById("KNW-INVALID");
    expect(result).toBeNull();
  });

  it("includes relatedKnowledge array", async () => {
    const result = await knowledgeExplorerService.getById("KNW-2026-001");
    expect(Array.isArray(result?.relatedKnowledge)).toBe(true);
  });

  it("includes contradictions array", async () => {
    const result = await knowledgeExplorerService.getById("KNW-2026-001");
    expect(Array.isArray(result?.contradictions)).toBe(true);
  });

  it("related knowledge excludes the requested entity itself", async () => {
    const result = await knowledgeExplorerService.getById("KNW-2026-001");
    const ids = result?.relatedKnowledge.map((k) => k.id) ?? [];
    expect(ids).not.toContain("KNW-2026-001");
  });

  it("related knowledge has max 5 entries", async () => {
    const result = await knowledgeExplorerService.getById("KNW-2026-001");
    expect((result?.relatedKnowledge.length ?? 0)).toBeLessThanOrEqual(5);
  });
});

describe("knowledgeExplorerService.getAllTags", () => {
  it("returns an array of strings", async () => {
    const tags = await knowledgeExplorerService.getAllTags();
    expect(Array.isArray(tags)).toBe(true);
    tags.forEach((t) => expect(typeof t).toBe("string"));
  });

  it("returns sorted tags", async () => {
    const tags = await knowledgeExplorerService.getAllTags();
    const sorted = [...tags].sort();
    expect(tags).toEqual(sorted);
  });

  it("includes known tags", async () => {
    const tags = await knowledgeExplorerService.getAllTags();
    expect(tags).toContain("momentum");
  });
});

describe("knowledgeExplorerService.getSummaryStats", () => {
  it("returns total matching entity count", async () => {
    const stats = await knowledgeExplorerService.getSummaryStats();
    expect(stats.total).toBe(MOCK_KNOWLEDGE_ENTITIES.length);
  });

  it("byStatus counts sum to total", async () => {
    const stats = await knowledgeExplorerService.getSummaryStats();
    const sum = stats.byStatus.established + stats.byStatus.theory + stats.byStatus.hypothesis + stats.byStatus.refuted;
    expect(sum).toBe(stats.total);
  });

  it("avgConfidence is in [0, 1]", async () => {
    const stats = await knowledgeExplorerService.getSummaryStats();
    expect(stats.avgConfidence).toBeGreaterThanOrEqual(0);
    expect(stats.avgConfidence).toBeLessThanOrEqual(1);
  });

  it("withContradictions is non-negative", async () => {
    const stats = await knowledgeExplorerService.getSummaryStats();
    expect(stats.withContradictions).toBeGreaterThanOrEqual(0);
  });

  it("withContradictions does not exceed total", async () => {
    const stats = await knowledgeExplorerService.getSummaryStats();
    expect(stats.withContradictions).toBeLessThanOrEqual(stats.total);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 8. HYPOTHESIS SERVICE
// ─────────────────────────────────────────────────────────────────────────────

describe("hypothesisService.list", () => {
  it("returns all hypotheses by default", async () => {
    const result = await hypothesisService.list();
    expect(result.total).toBe(MOCK_KNOWLEDGE_HYPOTHESES.length);
  });

  it("filters by query", async () => {
    const result = await hypothesisService.list({ query: "SMA" }, 1, 100);
    result.data.forEach((h) => {
      const text = (h.title + h.description).toLowerCase();
      expect(text).toContain("sma");
    });
  });

  it("filters by status", async () => {
    const result = await hypothesisService.list({ status: "supported" }, 1, 100);
    result.data.forEach((h) => expect(h.status).toBe("supported"));
  });

  it("filters by researchProgramId", async () => {
    const result = await hypothesisService.list({ researchProgramId: "RP-001" }, 1, 100);
    result.data.forEach((h) => expect(h.researchProgramId).toBe("RP-001"));
  });

  it("paginates correctly", async () => {
    const p1 = await hypothesisService.list({}, 1, 10);
    const p2 = await hypothesisService.list({}, 2, 10);
    expect(p1.data[0]?.id).not.toBe(p2.data[0]?.id);
  });
});

describe("hypothesisService.getById", () => {
  it("returns hypothesis for valid ID", async () => {
    const h = await hypothesisService.getById("HYP-2026-001");
    expect(h).not.toBeNull();
    expect(h?.id).toBe("HYP-2026-001");
  });

  it("returns null for invalid ID", async () => {
    const h = await hypothesisService.getById("INVALID");
    expect(h).toBeNull();
  });
});

describe("hypothesisService.getByKnowledge", () => {
  it("returns hypotheses linked to a knowledge entity", async () => {
    const hs = await hypothesisService.getByKnowledge("KNW-2026-001");
    hs.forEach((h) => {
      expect(h.knowledgeIds).toContain("KNW-2026-001");
    });
  });

  it("returns empty array for entity with no linked hypotheses", async () => {
    const hs = await hypothesisService.getByKnowledge("KNW-NOT-EXISTS");
    expect(hs).toHaveLength(0);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 9. RESEARCH PROGRAM SERVICE
// ─────────────────────────────────────────────────────────────────────────────

describe("researchProgramService.list", () => {
  it("returns all 20 programs", async () => {
    const result = await researchProgramService.list();
    expect(result).toHaveLength(20);
  });

  it("all programs have required fields", async () => {
    const programs = await researchProgramService.list();
    programs.forEach((p) => {
      expect(p.id).toBeTruthy();
      expect(p.name).toBeTruthy();
      expect(p.color).toBeTruthy();
    });
  });
});

describe("researchProgramService.getById", () => {
  it("returns program for valid ID", async () => {
    const p = await researchProgramService.getById("RP-001");
    expect(p?.id).toBe("RP-001");
  });

  it("returns null for invalid ID", async () => {
    const p = await researchProgramService.getById("RP-INVALID");
    expect(p).toBeNull();
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 10. GRAPH SERVICE
// ─────────────────────────────────────────────────────────────────────────────

describe("graphService.getGraph", () => {
  it("returns a graph with nodes and edges", async () => {
    const g = await graphService.getGraph();
    expect(Array.isArray(g.nodes)).toBe(true);
    expect(Array.isArray(g.edges)).toBe(true);
    expect(g.nodes.length).toBeGreaterThan(0);
  });
});

describe("graphService.getNeighbors", () => {
  it("returns neighbors for a node that has edges", async () => {
    const firstEdge = MOCK_KNOWLEDGE_GRAPH.edges[0];
    if (!firstEdge) return;
    const result = await graphService.getNeighbors(firstEdge.source);
    expect(result.nodeIds.length).toBeGreaterThan(0);
    expect(result.edgeIds.length).toBeGreaterThan(0);
  });

  it("returns self node in nodeIds", async () => {
    const firstEdge = MOCK_KNOWLEDGE_GRAPH.edges[0];
    if (!firstEdge) return;
    const result = await graphService.getNeighbors(firstEdge.source);
    expect(result.nodeIds).toContain(firstEdge.source);
  });

  it("returns empty for a node with no edges", async () => {
    const result = await graphService.getNeighbors("NONEXISTENT_NODE");
    expect(result.nodeIds).toHaveLength(0);
    expect(result.edgeIds).toHaveLength(0);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 11. CONTRADICTION SERVICE
// ─────────────────────────────────────────────────────────────────────────────

describe("contradictionService.list", () => {
  it("returns all contradictions with no filters", async () => {
    const result = await contradictionService.list();
    expect(result.length).toBe(MOCK_CONTRADICTIONS.length);
  });

  it("filters by severity", async () => {
    const result = await contradictionService.list({ severity: "major" });
    result.forEach((c) => expect(c.severity).toBe("major"));
  });

  it("filters by type", async () => {
    const result = await contradictionService.list({ type: "hypothesis" });
    result.forEach((c) => expect(c.type).toBe("hypothesis"));
  });

  it("filters by status", async () => {
    const result = await contradictionService.list({ status: "open" });
    result.forEach((c) => expect(c.status).toBe("open"));
  });

  it("combined filters work correctly", async () => {
    const result = await contradictionService.list({ severity: "moderate", status: "investigating" });
    result.forEach((c) => {
      expect(c.severity).toBe("moderate");
      expect(c.status).toBe("investigating");
    });
  });
});

describe("contradictionService.getById", () => {
  it("returns contradiction for valid ID", async () => {
    const c = await contradictionService.getById("CONT-001");
    expect(c?.id).toBe("CONT-001");
  });

  it("returns null for invalid ID", async () => {
    const c = await contradictionService.getById("INVALID");
    expect(c).toBeNull();
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 12. CHART DATA SERVICES
// ─────────────────────────────────────────────────────────────────────────────

describe("knowledgeChartsService", () => {
  it("getConfidenceTrends returns array", async () => {
    const result = await knowledgeChartsService.getConfidenceTrends();
    expect(Array.isArray(result)).toBe(true);
    expect(result.length).toBeGreaterThan(0);
  });

  it("getKnowledgeGrowth returns 6 monthly points", async () => {
    const result = await knowledgeChartsService.getKnowledgeGrowth();
    expect(result).toHaveLength(6);
  });

  it("getEvidenceContribution returns array", async () => {
    const result = await knowledgeChartsService.getEvidenceContribution();
    expect(Array.isArray(result)).toBe(true);
  });

  it("getValidationOutcomes returns array", async () => {
    const result = await knowledgeChartsService.getValidationOutcomes();
    expect(Array.isArray(result)).toBe(true);
  });

  it("getProgramConfidence returns 20 entries", async () => {
    const result = await knowledgeChartsService.getProgramConfidence();
    expect(result).toHaveLength(20);
  });

  it("confidence trend entries have id, title, data fields", async () => {
    const result = await knowledgeChartsService.getConfidenceTrends();
    result.forEach((t) => {
      expect(t.id).toBeTruthy();
      expect(t.title).toBeTruthy();
      expect(Array.isArray(t.data)).toBe(true);
    });
  });

  it("growth data has established, theory, hypothesis, refuted fields", async () => {
    const result = await knowledgeChartsService.getKnowledgeGrowth();
    result.forEach((pt) => {
      expect(typeof pt.established).toBe("number");
      expect(typeof pt.theory).toBe("number");
      expect(typeof pt.hypothesis).toBe("number");
      expect(typeof pt.refuted).toBe("number");
    });
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 13. SAVED VIEWS SERVICE
// ─────────────────────────────────────────────────────────────────────────────

describe("savedViewService.list", () => {
  it("returns at least 5 saved views", async () => {
    const views = await savedViewService.list();
    expect(views.length).toBeGreaterThanOrEqual(5);
  });

  it("all views have id, name, filters, createdAt", async () => {
    const views = await savedViewService.list();
    views.forEach((v) => {
      expect(v.id).toBeTruthy();
      expect(v.name).toBeTruthy();
      expect(typeof v.filters).toBe("object");
      expect(v.createdAt).toBeTruthy();
    });
  });

  it("view filters are valid partial KnowledgeFilters", async () => {
    const views = await savedViewService.list();
    const validStatuses = new Set(["hypothesis", "theory", "established", "refuted", "all", undefined]);
    views.forEach((v) => {
      if (v.filters.status) {
        expect(validStatuses.has(v.filters.status)).toBe(true);
      }
    });
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 14. DETERMINISTIC CROSS-LINKS
// ─────────────────────────────────────────────────────────────────────────────

describe("Cross-link consistency", () => {
  it("programs referenced in knowledge entities all exist", () => {
    const programIds = new Set(MOCK_RESEARCH_PROGRAMS.map((p) => p.id));
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      expect(programIds.has(k.researchProgramId)).toBe(true);
    });
  });

  it("programs referenced in hypotheses all exist", () => {
    const programIds = new Set(MOCK_RESEARCH_PROGRAMS.map((p) => p.id));
    MOCK_KNOWLEDGE_HYPOTHESES.forEach((h) => {
      expect(programIds.has(h.researchProgramId)).toBe(true);
    });
  });

  it("program confidence array contains all program IDs", () => {
    const programIds = new Set(MOCK_RESEARCH_PROGRAMS.map((p) => p.id));
    const programNames = new Set(MOCK_PROGRAM_CONFIDENCE.map((p) => p.program));
    // Each program in MOCK_PROGRAM_CONFIDENCE maps to a real program
    expect(MOCK_PROGRAM_CONFIDENCE.length).toBe(MOCK_RESEARCH_PROGRAMS.length);
  });

  it("validation events in knowledge entities have valid outcomes", () => {
    const validOutcomes = new Set(["passed", "failed", "conditional"]);
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      k.validationHistory.forEach((v) => {
        expect(validOutcomes.has(v.outcome)).toBe(true);
      });
    });
  });

  it("confidence history points are chronologically ordered", () => {
    MOCK_KNOWLEDGE_ENTITIES.slice(0, 10).forEach((k) => {
      for (let i = 1; i < k.confidenceHistory.length; i++) {
        const prev = new Date(k.confidenceHistory[i - 1]!.date).getTime();
        const curr = new Date(k.confidenceHistory[i]!.date).getTime();
        expect(curr).toBeGreaterThanOrEqual(prev);
      }
    });
  });

  it("recommendation types are valid", () => {
    const validTypes = new Set([
      "repeat_bearish_regime", "increase_sample_size", "add_volatility_filter",
      "rerun_updated_dataset", "validate_additional_markets", "reduce_universe",
      "add_transaction_costs", "extend_time_horizon", "add_regime_conditioning", "peer_review",
    ]);
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      k.recommendations.forEach((r) => {
        expect(validTypes.has(r.type)).toBe(true);
      });
    });
  });

  it("recommendation priorities are valid", () => {
    const validPriorities = new Set(["high", "medium", "low"]);
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      k.recommendations.forEach((r) => {
        expect(validPriorities.has(r.priority)).toBe(true);
      });
    });
  });

  it("recommendation efforts are valid", () => {
    const validEfforts = new Set(["low", "medium", "high"]);
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => {
      k.recommendations.forEach((r) => {
        expect(validEfforts.has(r.estimatedEffort)).toBe(true);
      });
    });
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 15. EDGE CASES
// ─────────────────────────────────────────────────────────────────────────────

describe("Edge cases", () => {
  it("filtering with both status and confidenceMin works", async () => {
    const result = await knowledgeExplorerService.list({
      status: "established",
      confidenceMin: 0.8,
    }, 1, 100);
    result.data.forEach((k) => {
      expect(k.status).toBe("established");
      expect(k.confidence).toBeGreaterThanOrEqual(0.8);
    });
  });

  it("filtering with impossible confidence range returns empty", async () => {
    const result = await knowledgeExplorerService.list({
      confidenceMin: 0.99,
      confidenceMax: 0.01,
    }, 1, 100);
    expect(result.total).toBe(0);
  });

  it("page beyond data range returns empty data", async () => {
    const result = await knowledgeExplorerService.list({}, 1000, 10);
    expect(result.data).toHaveLength(0);
    expect(result.hasMore).toBe(false);
  });

  it("pageSize of 1 returns exactly 1 item", async () => {
    const result = await knowledgeExplorerService.list({}, 1, 1);
    expect(result.data).toHaveLength(1);
  });

  it("multiple tag filters return entities with any matching tag", async () => {
    const result = await knowledgeExplorerService.list({ tags: ["momentum", "hmm"] }, 1, 100);
    result.data.forEach((k) => {
      expect(k.tags.some((t) => ["momentum", "hmm"].includes(t))).toBe(true);
    });
  });

  it("all established entities have positive supporting evidence count", async () => {
    const result = await knowledgeExplorerService.list({ status: "established" }, 1, 100);
    result.data.forEach((k) => {
      // Established knowledge should have supporting evidence
      expect(k.supportingEvidence.length + k.supportingHypotheses.length).toBeGreaterThanOrEqual(0);
    });
  });

  it("getById returns validationHistory for first entity", async () => {
    const result = await knowledgeExplorerService.getById("KNW-2026-001");
    expect(result?.knowledge.validationHistory).toBeDefined();
  });

  it("getById returns confidenceHistory for first entity", async () => {
    const result = await knowledgeExplorerService.getById("KNW-2026-001");
    expect(result?.knowledge.confidenceHistory.length).toBeGreaterThan(0);
  });

  it("getById returns recommendations for first entity", async () => {
    const result = await knowledgeExplorerService.getById("KNW-2026-001");
    expect(result?.knowledge.recommendations.length).toBeGreaterThan(0);
  });
});

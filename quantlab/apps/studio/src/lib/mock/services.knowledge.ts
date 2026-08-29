/**
 * Knowledge Explorer Mock API Services
 * Deterministic, paginated, filterable – no backend required.
 */

import type {
  KnowledgeEntity,
  KnowledgeHypothesis,
  ResearchProgram,
  KnowledgeGraph,
  Contradiction,
  KnowledgeFilters,
  KnowledgeListResponse,
  KnowledgeDetailResponse,
  SavedView,
} from "@/types/knowledge";

import {
  MOCK_KNOWLEDGE_ENTITIES,
  MOCK_KNOWLEDGE_HYPOTHESES,
  MOCK_RESEARCH_PROGRAMS,
  MOCK_KNOWLEDGE_GRAPH,
  MOCK_CONTRADICTIONS,
  MOCK_CONFIDENCE_TRENDS,
  MOCK_KNOWLEDGE_GROWTH_EXPLORER,
  MOCK_EVIDENCE_CONTRIBUTION,
  MOCK_VALIDATION_OUTCOMES,
  MOCK_PROGRAM_CONFIDENCE,
} from "./knowledge-explorer";

const delay = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));
const latency = (min = 80, max = 350) =>
  delay(Math.floor(Math.random() * (max - min) + min));

function paginate<T>(data: T[], page: number, pageSize: number) {
  const start = (page - 1) * pageSize;
  return {
    data: data.slice(start, start + pageSize),
    total: data.length,
    page,
    pageSize,
    hasMore: start + pageSize < data.length,
  };
}

// ── Default Saved Views ──────────────────────────────────────────────────────

const DEFAULT_SAVED_VIEWS: SavedView[] = [
  { id: "sv-001", name: "High Confidence", filters: { confidenceMin: 0.85, status: "established", sortBy: "confidence", sortOrder: "desc" }, createdAt: "2026-01-01T00:00:00Z" },
  { id: "sv-002", name: "Needs Validation", filters: { status: "theory", confidenceMin: 0.6, confidenceMax: 0.84, sortBy: "updatedAt", sortOrder: "asc" }, createdAt: "2026-01-05T00:00:00Z" },
  { id: "sv-003", name: "Open Hypotheses", filters: { status: "hypothesis", sortBy: "confidence", sortOrder: "asc" }, createdAt: "2026-01-10T00:00:00Z" },
  { id: "sv-004", name: "Contradicted Knowledge", filters: { sortBy: "citations", sortOrder: "desc" }, createdAt: "2026-01-15T00:00:00Z" },
  { id: "sv-005", name: "SMA Program", filters: { researchProgramId: "RP-001" }, createdAt: "2026-01-20T00:00:00Z" },
];

// ── Filter logic ─────────────────────────────────────────────────────────────

function applyFilters(
  items: KnowledgeEntity[],
  filters: Partial<KnowledgeFilters>
): KnowledgeEntity[] {
  let result = [...items];

  if (filters.query && filters.query.trim()) {
    const q = filters.query.toLowerCase();
    result = result.filter(
      (k) =>
        k.title.toLowerCase().includes(q) ||
        k.summary.toLowerCase().includes(q) ||
        k.tags.some((t) => t.includes(q)) ||
        k.id.toLowerCase().includes(q) ||
        k.researchProgramId.toLowerCase().includes(q)
    );
  }

  if (filters.status && filters.status !== "all") {
    result = result.filter((k) => k.status === filters.status);
  }

  if (filters.researchProgramId && filters.researchProgramId !== "all") {
    result = result.filter((k) => k.researchProgramId === filters.researchProgramId);
  }

  if (filters.confidenceMin !== undefined) {
    result = result.filter((k) => k.confidence >= filters.confidenceMin!);
  }

  if (filters.confidenceMax !== undefined) {
    result = result.filter((k) => k.confidence <= filters.confidenceMax!);
  }

  if (filters.tags && filters.tags.length > 0) {
    result = result.filter((k) => filters.tags!.some((t) => k.tags.includes(t)));
  }

  if (filters.researcherId && filters.researcherId !== "all") {
    result = result.filter((k) => k.researcherId === filters.researcherId);
  }

  if (filters.dateFrom) {
    const from = new Date(filters.dateFrom).getTime();
    result = result.filter((k) => new Date(k.createdAt).getTime() >= from);
  }

  if (filters.dateTo) {
    const to = new Date(filters.dateTo).getTime();
    result = result.filter((k) => new Date(k.createdAt).getTime() <= to);
  }

  // Sort
  const sortBy = filters.sortBy ?? "confidence";
  const sortOrder = filters.sortOrder ?? "desc";
  result.sort((a, b) => {
    let av: number | string = 0;
    let bv: number | string = 0;
    if (sortBy === "confidence") { av = a.confidence; bv = b.confidence; }
    else if (sortBy === "updatedAt") { av = a.updatedAt; bv = b.updatedAt; }
    else if (sortBy === "citations") { av = a.citations; bv = b.citations; }
    else if (sortBy === "title") { av = a.title; bv = b.title; }
    if (typeof av === "number" && typeof bv === "number") {
      return sortOrder === "desc" ? bv - av : av - bv;
    }
    const cmp = String(av).localeCompare(String(bv));
    return sortOrder === "desc" ? -cmp : cmp;
  });

  return result;
}

// ── Knowledge Service ────────────────────────────────────────────────────────

export const knowledgeExplorerService = {
  async list(
    filters: Partial<KnowledgeFilters> = {},
    page = 1,
    pageSize = 20
  ): Promise<KnowledgeListResponse> {
    await latency();
    const filtered = applyFilters(MOCK_KNOWLEDGE_ENTITIES, filters);
    return paginate(filtered, page, pageSize);
  },

  async getById(id: string): Promise<KnowledgeDetailResponse | null> {
    await latency(60, 200);
    const knowledge = MOCK_KNOWLEDGE_ENTITIES.find((k) => k.id === id);
    if (!knowledge) return null;

    const relatedKnowledge = MOCK_KNOWLEDGE_ENTITIES.filter(
      (k) =>
        k.id !== id &&
        (k.researchProgramId === knowledge.researchProgramId ||
          k.tags.some((t) => knowledge.tags.includes(t)))
    ).slice(0, 5);

    const contradictions = MOCK_CONTRADICTIONS.filter(
      (c) => c.entityAId === id || c.entityBId === id
    );

    return { knowledge, relatedKnowledge, contradictions };
  },

  async getAllTags(): Promise<string[]> {
    await latency(40, 120);
    const tags = new Set<string>();
    MOCK_KNOWLEDGE_ENTITIES.forEach((k) => k.tags.forEach((t) => tags.add(t)));
    return Array.from(tags).sort();
  },

  async getSummaryStats() {
    await latency(40, 120);
    const total = MOCK_KNOWLEDGE_ENTITIES.length;
    const byStatus = {
      established: MOCK_KNOWLEDGE_ENTITIES.filter((k) => k.status === "established").length,
      theory: MOCK_KNOWLEDGE_ENTITIES.filter((k) => k.status === "theory").length,
      hypothesis: MOCK_KNOWLEDGE_ENTITIES.filter((k) => k.status === "hypothesis").length,
      refuted: MOCK_KNOWLEDGE_ENTITIES.filter((k) => k.status === "refuted").length,
    };
    const avgConfidence =
      MOCK_KNOWLEDGE_ENTITIES.reduce((s, k) => s + k.confidence, 0) / total;
    const withContradictions = MOCK_KNOWLEDGE_ENTITIES.filter(
      (k) => k.contradictingEvidence.length > 0 || k.contradictingHypotheses.length > 0
    ).length;
    return { total, byStatus, avgConfidence: +avgConfidence.toFixed(2), withContradictions };
  },
};

// ── Hypothesis Service ───────────────────────────────────────────────────────

export const hypothesisService = {
  async list(
    filters: { query?: string; status?: string; researchProgramId?: string } = {},
    page = 1,
    pageSize = 20
  ) {
    await latency();
    let result = [...MOCK_KNOWLEDGE_HYPOTHESES];
    if (filters.query) {
      const q = filters.query.toLowerCase();
      result = result.filter(
        (h) => h.title.toLowerCase().includes(q) || h.description.toLowerCase().includes(q)
      );
    }
    if (filters.status && filters.status !== "all") {
      result = result.filter((h) => h.status === filters.status);
    }
    if (filters.researchProgramId && filters.researchProgramId !== "all") {
      result = result.filter((h) => h.researchProgramId === filters.researchProgramId);
    }
    return paginate(result, page, pageSize);
  },

  async getById(id: string): Promise<KnowledgeHypothesis | null> {
    await latency(60, 180);
    return MOCK_KNOWLEDGE_HYPOTHESES.find((h) => h.id === id) ?? null;
  },

  async getByKnowledge(knowledgeId: string): Promise<KnowledgeHypothesis[]> {
    await latency(60, 180);
    return MOCK_KNOWLEDGE_HYPOTHESES.filter((h) => h.knowledgeIds.includes(knowledgeId));
  },
};

// ── Research Program Service ─────────────────────────────────────────────────

export const researchProgramService = {
  async list(): Promise<ResearchProgram[]> {
    await latency(80, 200);
    return MOCK_RESEARCH_PROGRAMS;
  },

  async getById(id: string): Promise<ResearchProgram | null> {
    await latency(60, 160);
    return MOCK_RESEARCH_PROGRAMS.find((r) => r.id === id) ?? null;
  },
};

// ── Graph Service ─────────────────────────────────────────────────────────────

export const graphService = {
  async getGraph(): Promise<KnowledgeGraph> {
    await latency(100, 400);
    return MOCK_KNOWLEDGE_GRAPH;
  },

  async getNeighbors(nodeId: string): Promise<{ nodeIds: string[]; edgeIds: string[] }> {
    await latency(60, 180);
    const edges = MOCK_KNOWLEDGE_GRAPH.edges.filter(
      (e) => e.source === nodeId || e.target === nodeId
    );
    const nodeIds = new Set<string>();
    edges.forEach((e) => { nodeIds.add(e.source); nodeIds.add(e.target); });
    return { nodeIds: Array.from(nodeIds), edgeIds: edges.map((e) => e.id) };
  },
};

// ── Contradiction Service ────────────────────────────────────────────────────

export const contradictionService = {
  async list(
    filters: { severity?: string | undefined; type?: string | undefined; status?: string | undefined } = {}
  ): Promise<Contradiction[]> {
    await latency();
    let result = [...MOCK_CONTRADICTIONS];
    if (filters.severity) result = result.filter((c) => c.severity === filters.severity);
    if (filters.type) result = result.filter((c) => c.type === filters.type);
    if (filters.status) result = result.filter((c) => c.status === filters.status);
    return result;
  },

  async getById(id: string): Promise<Contradiction | null> {
    await latency(60, 160);
    return MOCK_CONTRADICTIONS.find((c) => c.id === id) ?? null;
  },
};

// ── Chart Data Services ──────────────────────────────────────────────────────

export const knowledgeChartsService = {
  async getConfidenceTrends() {
    await latency(100, 300);
    return MOCK_CONFIDENCE_TRENDS;
  },

  async getKnowledgeGrowth() {
    await latency(100, 300);
    return MOCK_KNOWLEDGE_GROWTH_EXPLORER;
  },

  async getEvidenceContribution() {
    await latency(80, 220);
    return MOCK_EVIDENCE_CONTRIBUTION;
  },

  async getValidationOutcomes() {
    await latency(80, 220);
    return MOCK_VALIDATION_OUTCOMES;
  },

  async getProgramConfidence() {
    await latency(80, 220);
    return MOCK_PROGRAM_CONFIDENCE;
  },
};

// ── Saved Views Service ──────────────────────────────────────────────────────

export const savedViewService = {
  async list(): Promise<SavedView[]> {
    await latency(60, 160);
    return DEFAULT_SAVED_VIEWS;
  },
};

/**
 * Evidence Explorer Mock API Service
 * Simulates realistic REST API with filtering, pagination, search, comparison and graph endpoints.
 */

import type { RichEvidence, EvidenceFilters, EvidenceSort, EvidenceRelationship, TimelineEvent, GraphNode, GraphEdge } from "@/types/evidence";
import type { PaginatedResponse } from "@/types";
import {
  RICH_EVIDENCE,
  EVIDENCE_RELATIONSHIPS,
  EVIDENCE_TIMELINE,
  EVIDENCE_TYPE_DISTRIBUTION,
  EVIDENCE_GROWTH_BY_MONTH,
  VALIDATION_OUTCOME_DISTRIBUTION,
  HYPOTHESES,
  RESEARCH_PROGRAMS,
  DATASET_SUMMARIES,
} from "./evidence-explorer";

const delay = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));
const latency = (min = 120, max = 480) => delay(Math.floor(Math.random() * (max - min) + min));

function paginate<T>(data: T[], page = 1, pageSize = 20): PaginatedResponse<T> {
  const start = (page - 1) * pageSize;
  const slice = data.slice(start, start + pageSize);
  return { data: slice, total: data.length, page, pageSize, hasMore: start + pageSize < data.length };
}

function applyFilters(evidence: RichEvidence[], filters: Partial<EvidenceFilters>): RichEvidence[] {
  return evidence.filter((ev) => {
    if (filters.search) {
      const q = filters.search.toLowerCase();
      const match =
        ev.title.toLowerCase().includes(q) ||
        ev.summary.toLowerCase().includes(q) ||
        ev.id.toLowerCase().includes(q) ||
        ev.tags.some((t) => t.toLowerCase().includes(q)) ||
        ev.researcher.name.toLowerCase().includes(q) ||
        ev.experimentId.toLowerCase().includes(q) ||
        ev.hypothesisId.toLowerCase().includes(q);
      if (!match) return false;
    }
    if (filters.types && filters.types.length > 0 && !filters.types.includes(ev.type)) return false;
    if (filters.validationStatuses && filters.validationStatuses.length > 0 && !filters.validationStatuses.includes(ev.validationStatus)) return false;
    if (filters.researchPrograms && filters.researchPrograms.length > 0 && !filters.researchPrograms.includes(ev.researchProgram)) return false;
    if (filters.datasets && filters.datasets.length > 0 && !filters.datasets.includes(ev.datasetId)) return false;
    if (filters.researchers && filters.researchers.length > 0 && !filters.researchers.includes(ev.researcher.id)) return false;
    if (filters.tags && filters.tags.length > 0 && !filters.tags.some((t) => ev.tags.includes(t))) return false;
    if (filters.confidenceMin !== undefined && ev.confidence < filters.confidenceMin) return false;
    if (filters.confidenceMax !== undefined && ev.confidence > filters.confidenceMax) return false;
    if (filters.dateFrom && new Date(ev.createdAt) < new Date(filters.dateFrom)) return false;
    if (filters.dateTo && new Date(ev.createdAt) > new Date(filters.dateTo)) return false;
    return true;
  });
}

function applySort(evidence: RichEvidence[], sort: EvidenceSort): RichEvidence[] {
  return [...evidence].sort((a, b) => {
    let av: string | number = 0;
    let bv: string | number = 0;
    switch (sort.field) {
      case "createdAt": av = new Date(a.createdAt).getTime(); bv = new Date(b.createdAt).getTime(); break;
      case "updatedAt": av = new Date(a.updatedAt).getTime(); bv = new Date(b.updatedAt).getTime(); break;
      case "confidence": av = a.confidence; bv = b.confidence; break;
      case "title": av = a.title; bv = b.title; break;
      case "type": av = a.type; bv = b.type; break;
      case "validationStatus": av = a.validationStatus; bv = b.validationStatus; break;
    }
    if (av < bv) return sort.direction === "asc" ? -1 : 1;
    if (av > bv) return sort.direction === "asc" ? 1 : -1;
    return 0;
  });
}

// ── Evidence Explorer Service ─────────────────────────────────────────────────

export const evidenceExplorerService = {
  async list(
    page = 1,
    pageSize = 20,
    filters: Partial<EvidenceFilters> = {},
    sort: EvidenceSort = { field: "updatedAt", direction: "desc" }
  ): Promise<PaginatedResponse<RichEvidence>> {
    await latency();
    const filtered = applyFilters(RICH_EVIDENCE, filters);
    const sorted = applySort(filtered, sort);
    return paginate(sorted, page, pageSize);
  },

  async getById(id: string): Promise<RichEvidence | null> {
    await latency(80, 200);
    return RICH_EVIDENCE.find((e) => e.id === id) ?? null;
  },

  async getByIds(ids: string[]): Promise<RichEvidence[]> {
    await latency(80, 200);
    return RICH_EVIDENCE.filter((e) => ids.includes(e.id));
  },

  async getRelationships(evidenceId: string): Promise<EvidenceRelationship[]> {
    await latency(80, 200);
    return EVIDENCE_RELATIONSHIPS.filter(
      (r) => r.sourceId === evidenceId || r.targetId === evidenceId
    );
  },

  async getAllRelationships(): Promise<EvidenceRelationship[]> {
    await latency(80, 200);
    return EVIDENCE_RELATIONSHIPS;
  },

  async getGraphData(
    focusIds?: string[]
  ): Promise<{ nodes: GraphNode[]; edges: GraphEdge[] }> {
    await latency(150, 350);

    // If focusIds provided, expand 1-hop neighbourhood
    let relevantRels = EVIDENCE_RELATIONSHIPS;
    let relevantEvIds: Set<string>;

    if (focusIds && focusIds.length > 0) {
      const focusSet = new Set(focusIds);
      relevantRels = EVIDENCE_RELATIONSHIPS.filter(
        (r) => focusSet.has(r.sourceId) || focusSet.has(r.targetId)
      );
      relevantEvIds = new Set(relevantRels.flatMap((r) => [r.sourceId, r.targetId]));
    } else {
      relevantEvIds = new Set(EVIDENCE_RELATIONSHIPS.flatMap((r) => [r.sourceId, r.targetId]));
    }

    const nodes: GraphNode[] = RICH_EVIDENCE
      .filter((e) => relevantEvIds.has(e.id))
      .map((e) => ({
        id: e.id,
        label: e.title.length > 40 ? e.title.slice(0, 37) + "…" : e.title,
        type: e.type,
        confidence: e.confidence,
        validationStatus: e.validationStatus,
      }));

    const edges: GraphEdge[] = relevantRels.map((r) => ({
      id: r.id,
      source: r.sourceId,
      target: r.targetId,
      kind: r.kind,
      strength: r.strength,
    }));

    return { nodes, edges };
  },

  async getTimeline(filters: {
    experimentId?: string;
    hypothesisId?: string;
    datasetId?: string;
    researchProgram?: string;
    dateFrom?: string;
    dateTo?: string;
  } = {}): Promise<TimelineEvent[]> {
    await latency(120, 300);
    return EVIDENCE_TIMELINE.filter((ev) => {
      if (filters.experimentId && ev.experimentId !== filters.experimentId) return false;
      if (filters.hypothesisId && ev.hypothesisId !== filters.hypothesisId) return false;
      if (filters.datasetId && ev.datasetId !== filters.datasetId) return false;
      if (filters.researchProgram && ev.researchProgram !== filters.researchProgram) return false;
      if (filters.dateFrom && new Date(ev.timestamp) < new Date(filters.dateFrom)) return false;
      if (filters.dateTo && new Date(ev.timestamp) > new Date(filters.dateTo)) return false;
      return true;
    }).sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
  },

  async getStats() {
    await latency(100, 250);
    return {
      total: RICH_EVIDENCE.length,
      typeDistribution: EVIDENCE_TYPE_DISTRIBUTION,
      growthByMonth: EVIDENCE_GROWTH_BY_MONTH,
      validationOutcomes: VALIDATION_OUTCOME_DISTRIBUTION,
      avgConfidence: Math.round((RICH_EVIDENCE.reduce((s, e) => s + e.confidence, 0) / RICH_EVIDENCE.length) * 100) / 100,
      relationshipCount: EVIDENCE_RELATIONSHIPS.length,
    };
  },

  async getFilterOptions() {
    await latency(80, 150);
    const allTags = [...new Set(RICH_EVIDENCE.flatMap((e) => e.tags))].sort();
    return {
      researchPrograms: RESEARCH_PROGRAMS,
      hypotheses: HYPOTHESES,
      datasets: DATASET_SUMMARIES,
      tags: allTags,
      researchers: [...new Map(RICH_EVIDENCE.map((e) => [e.researcher.id, e.researcher])).values()],
    };
  },

  async compare(ids: [string, ...string[]]): Promise<RichEvidence[]> {
    await latency(100, 250);
    return RICH_EVIDENCE.filter((e) => ids.includes(e.id));
  },

  async search(query: string, limit = 10): Promise<RichEvidence[]> {
    await latency(80, 180);
    if (!query.trim()) return [];
    const q = query.toLowerCase();
    return RICH_EVIDENCE.filter(
      (e) =>
        e.title.toLowerCase().includes(q) ||
        e.id.toLowerCase().includes(q) ||
        e.tags.some((t) => t.toLowerCase().includes(q)) ||
        e.summary.toLowerCase().includes(q)
    ).slice(0, limit);
  },
};

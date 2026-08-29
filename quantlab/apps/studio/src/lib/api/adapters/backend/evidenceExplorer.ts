/**
 * Backend Adapter – Evidence Explorer
 *
 * Expected Python API contract (all under /api/v1/evidence-explorer):
 *   GET  /list        – paginated filtered list
 *   GET  /:id         – single rich evidence record
 *   GET  /batch       – multi-id fetch
 *   GET  /relationships/:id
 *   GET  /relationships
 *   GET  /graph
 *   GET  /timeline
 *   GET  /stats
 *   GET  /filter-options
 *   POST /compare     – body: { ids: string[] }
 *   GET  /search?q=…&limit=…
 */

import type { EvidenceExplorerAdapter } from "../types";
import { getApiClient } from "../../client";
import type { RichEvidence, EvidenceFilters, EvidenceSort, EvidenceRelationship, TimelineEvent, GraphNode, GraphEdge } from "@/types/evidence";
import type { PaginatedResponse } from "@/types";

const BASE = "/api/v1/evidence-explorer";

export const evidenceExplorerBackendAdapter: EvidenceExplorerAdapter = {
  async list(page = 1, pageSize = 20, filters = {}, sort = { field: "updatedAt", direction: "desc" }) {
    const params: Record<string, string | number | boolean | undefined> = {
      page,
      page_size: pageSize,
      sort_field: sort.field,
      sort_dir: sort.direction,
      search: filters.search || undefined,
      confidence_min: filters.confidenceMin,
      confidence_max: filters.confidenceMax,
      date_from: filters.dateFrom || undefined,
      date_to: filters.dateTo || undefined,
    };
    if (filters.types?.length) params["types"] = filters.types.join(",");
    if (filters.validationStatuses?.length) params["validation_statuses"] = filters.validationStatuses.join(",");
    if (filters.researchPrograms?.length) params["research_programs"] = filters.researchPrograms.join(",");
    if (filters.tags?.length) params["tags"] = filters.tags.join(",");
    if (filters.researchers?.length) params["researchers"] = filters.researchers.join(",");

    const res = await getApiClient().get<PaginatedResponse<RichEvidence>>(`${BASE}/list`, params);
    return res.data;
  },

  async getById(id: string): Promise<RichEvidence | null> {
    const { QuantLabApiError } = await import("../../errors");
    try {
      const res = await getApiClient().get<RichEvidence>(`${BASE}/${id}`);
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },

  async getByIds(ids: string[]): Promise<RichEvidence[]> {
    if (ids.length === 0) return [];
    const res = await getApiClient().get<RichEvidence[]>(`${BASE}/batch`, {
      ids: ids.join(","),
    });
    return res.data;
  },

  async getRelationships(evidenceId: string): Promise<EvidenceRelationship[]> {
    const res = await getApiClient().get<EvidenceRelationship[]>(
      `${BASE}/relationships/${evidenceId}`
    );
    return res.data;
  },

  async getAllRelationships(): Promise<EvidenceRelationship[]> {
    const res = await getApiClient().get<EvidenceRelationship[]>(`${BASE}/relationships`);
    return res.data;
  },

  async getGraphData(focusIds?: string[]): Promise<{ nodes: GraphNode[]; edges: GraphEdge[] }> {
    const params: Record<string, string | undefined> = {};
    if (focusIds?.length) params["focus"] = focusIds.join(",");
    const res = await getApiClient().get<{ nodes: GraphNode[]; edges: GraphEdge[] }>(
      `${BASE}/graph`,
      params
    );
    return res.data;
  },

  async getTimeline(filters = {}): Promise<TimelineEvent[]> {
    const res = await getApiClient().get<TimelineEvent[]>(`${BASE}/timeline`, filters as Record<string, string | undefined>);
    return res.data;
  },

  async getStats() {
    const res = await getApiClient().get<{
      total: number;
      typeDistribution: Array<{ type: string; count: number; pct: number }>;
      growthByMonth: Array<{ month: string; count: number; cumulative: number }>;
      validationOutcomes: Array<{ status: string; count: number; pct: number }>;
      avgConfidence: number;
      relationshipCount: number;
    }>(`${BASE}/stats`);
    return res.data;
  },

  async getFilterOptions() {
    const res = await getApiClient().get<{
      researchPrograms: string[];
      hypotheses: Array<{ id: string; title: string; program: string }>;
      datasets: Array<{ id: string; name: string; source: string; startDate: string; endDate: string; rowCount: number }>;
      tags: string[];
      researchers: Array<{ id: string; name: string; email: string; role: string }>;
    }>(`${BASE}/filter-options`);
    return res.data;
  },

  async compare(ids: [string, ...string[]]): Promise<RichEvidence[]> {
    const res = await getApiClient().post<RichEvidence[]>(`${BASE}/compare`, { ids });
    return res.data;
  },

  async search(query: string, limit = 10): Promise<RichEvidence[]> {
    if (!query.trim()) return [];
    const res = await getApiClient().get<RichEvidence[]>(`${BASE}/search`, { q: query, limit });
    return res.data;
  },
};

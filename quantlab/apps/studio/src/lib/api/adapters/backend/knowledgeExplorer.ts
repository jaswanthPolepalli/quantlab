/**
 * Backend Adapter – Knowledge Explorer
 *
 * Expected Python API contract (all under /api/v1/knowledge-explorer):
 *   GET  /knowledge                – list with filters
 *   GET  /knowledge/:id            – detail
 *   GET  /knowledge/tags           – tag list
 *   GET  /knowledge/stats          – summary stats
 *   GET  /hypotheses               – list
 *   GET  /hypotheses/:id
 *   GET  /hypotheses/by-knowledge/:id
 *   GET  /programs                 – list
 *   GET  /programs/:id
 *   GET  /graph
 *   GET  /graph/neighbors/:nodeId
 *   GET  /contradictions
 *   GET  /contradictions/:id
 *   GET  /charts/confidence-trends
 *   GET  /charts/knowledge-growth
 *   GET  /charts/evidence-contribution
 *   GET  /charts/validation-outcomes
 *   GET  /charts/program-confidence
 *   GET  /saved-views
 */

import type { KnowledgeExplorerAdapter } from "../types";
import { getApiClient } from "../../client";
import { QuantLabApiError } from "../../errors";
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
import type { PaginatedResponse } from "@/types";

const BASE = "/api/v1/knowledge-explorer";

export const knowledgeExplorerBackendAdapter: KnowledgeExplorerAdapter = {
  async listKnowledge(filters = {}, page = 1, pageSize = 20): Promise<KnowledgeListResponse> {
    const params: Record<string, string | number | boolean | undefined> = {
      page,
      page_size: pageSize,
      query: (filters as KnowledgeFilters).query || undefined,
      status: (filters as KnowledgeFilters).status || undefined,
      research_program_id: (filters as KnowledgeFilters).researchProgramId || undefined,
      confidence_min: (filters as KnowledgeFilters).confidenceMin,
      confidence_max: (filters as KnowledgeFilters).confidenceMax,
      date_from: (filters as KnowledgeFilters).dateFrom || undefined,
      date_to: (filters as KnowledgeFilters).dateTo || undefined,
      sort_by: (filters as KnowledgeFilters).sortBy || undefined,
      sort_order: (filters as KnowledgeFilters).sortOrder || undefined,
    };
    if ((filters as KnowledgeFilters).tags?.length) {
      params["tags"] = (filters as KnowledgeFilters).tags.join(",");
    }
    const res = await getApiClient().get<KnowledgeListResponse>(`${BASE}/knowledge`, params);
    return res.data;
  },

  async getKnowledgeById(id: string): Promise<KnowledgeDetailResponse | null> {
    try {
      const res = await getApiClient().get<KnowledgeDetailResponse>(`${BASE}/knowledge/${id}`);
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },

  async getAllTags(): Promise<string[]> {
    const res = await getApiClient().get<string[]>(`${BASE}/knowledge/tags`);
    return res.data;
  },

  async getSummaryStats() {
    const res = await getApiClient().get<{
      total: number;
      byStatus: { established: number; theory: number; hypothesis: number; refuted: number };
      avgConfidence: number;
      withContradictions: number;
    }>(`${BASE}/knowledge/stats`);
    return res.data;
  },

  async listHypotheses(filters = {}, page = 1, pageSize = 20): Promise<PaginatedResponse<KnowledgeHypothesis>> {
    const params: Record<string, string | number | undefined> = {
      page,
      page_size: pageSize,
      query: filters.query || undefined,
      status: filters.status || undefined,
      research_program_id: filters.researchProgramId || undefined,
    };
    const res = await getApiClient().get<PaginatedResponse<KnowledgeHypothesis>>(
      `${BASE}/hypotheses`,
      params
    );
    return res.data;
  },

  async getHypothesisById(id: string): Promise<KnowledgeHypothesis | null> {
    try {
      const res = await getApiClient().get<KnowledgeHypothesis>(`${BASE}/hypotheses/${id}`);
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },

  async getHypothesesByKnowledge(knowledgeId: string): Promise<KnowledgeHypothesis[]> {
    const res = await getApiClient().get<KnowledgeHypothesis[]>(
      `${BASE}/hypotheses/by-knowledge/${knowledgeId}`
    );
    return res.data;
  },

  async listPrograms(): Promise<ResearchProgram[]> {
    const res = await getApiClient().get<ResearchProgram[]>(`${BASE}/programs`);
    return res.data;
  },

  async getProgramById(id: string): Promise<ResearchProgram | null> {
    try {
      const res = await getApiClient().get<ResearchProgram>(`${BASE}/programs/${id}`);
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },

  async getGraph(): Promise<KnowledgeGraph> {
    const res = await getApiClient().get<KnowledgeGraph>(`${BASE}/graph`);
    return res.data;
  },

  async getGraphNeighbors(nodeId: string): Promise<{ nodeIds: string[]; edgeIds: string[] }> {
    const res = await getApiClient().get<{ nodeIds: string[]; edgeIds: string[] }>(
      `${BASE}/graph/neighbors/${nodeId}`
    );
    return res.data;
  },

  async listContradictions(filters = {}): Promise<Contradiction[]> {
    const res = await getApiClient().get<Contradiction[]>(`${BASE}/contradictions`, filters as Record<string, string | undefined>);
    return res.data;
  },

  async getContradictionById(id: string): Promise<Contradiction | null> {
    try {
      const res = await getApiClient().get<Contradiction>(`${BASE}/contradictions/${id}`);
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },

  async getConfidenceTrends() {
    const res = await getApiClient().get<Array<{ id: string; title: string; data: Array<{ date: string; confidence: number }> }>>(
      `${BASE}/charts/confidence-trends`
    );
    return res.data;
  },

  async getKnowledgeGrowth() {
    const res = await getApiClient().get<Array<{ month: string; established: number; theory: number; hypothesis: number; refuted: number; total: number }>>(
      `${BASE}/charts/knowledge-growth`
    );
    return res.data;
  },

  async getEvidenceContribution() {
    const res = await getApiClient().get<Array<{ name: string; value: number; color: string }>>(
      `${BASE}/charts/evidence-contribution`
    );
    return res.data;
  },

  async getValidationOutcomes() {
    const res = await getApiClient().get<Array<{ name: string; value: number; color: string }>>(
      `${BASE}/charts/validation-outcomes`
    );
    return res.data;
  },

  async getProgramConfidence() {
    const res = await getApiClient().get<Array<{ program: string; confidence: number; color: string }>>(
      `${BASE}/charts/program-confidence`
    );
    return res.data;
  },

  async listSavedViews(): Promise<SavedView[]> {
    const res = await getApiClient().get<SavedView[]>(`${BASE}/saved-views`);
    return res.data;
  },
};

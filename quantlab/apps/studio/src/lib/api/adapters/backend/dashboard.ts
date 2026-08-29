/**
 * Backend Adapter – Dashboard
 *
 * Expected Python API contract:
 *   GET /api/v1/dashboard/stats
 *   GET /api/v1/dashboard/research-progress
 *   GET /api/v1/dashboard/validation-status
 *   GET /api/v1/dashboard/evidence-summary
 *   GET /api/v1/dashboard/knowledge-growth
 */

import type { DashboardAdapter } from "../types";
import { getApiClient } from "../../client";
import type { DashboardStats, ResearchProgress } from "@/types";

export const dashboardBackendAdapter: DashboardAdapter = {
  async getStats(): Promise<DashboardStats> {
    const res = await getApiClient().get<DashboardStats>("/api/v1/dashboard/stats");
    return res.data;
  },

  async getResearchProgress(): Promise<ResearchProgress[]> {
    const res = await getApiClient().get<ResearchProgress[]>(
      "/api/v1/dashboard/research-progress"
    );
    return res.data;
  },

  async getValidationStatus() {
    const res = await getApiClient().get<
      Array<{ name: string; value: number; color: string }>
    >("/api/v1/dashboard/validation-status");
    return res.data;
  },

  async getEvidenceSummary() {
    const res = await getApiClient().get<
      Array<{ month: string; quantitative: number; qualitative: number; statistical: number }>
    >("/api/v1/dashboard/evidence-summary");
    return res.data;
  },

  async getKnowledgeGrowth() {
    const res = await getApiClient().get<
      Array<{ month: string; established: number; theory: number; hypothesis: number }>
    >("/api/v1/dashboard/knowledge-growth");
    return res.data;
  },
};

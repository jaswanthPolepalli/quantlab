/**
 * Backend Adapter – Evidence
 *
 * Expected Python API contract:
 *   GET /api/v1/evidence?page=1&page_size=20
 *   GET /api/v1/evidence/:id
 *   GET /api/v1/evidence?experiment_id=:id
 */

import type { EvidenceAdapter } from "../types";
import { getApiClient } from "../../client";
import { QuantLabApiError } from "../../errors";
import type { Evidence, PaginatedResponse } from "@/types";

export const evidenceBackendAdapter: EvidenceAdapter = {
  async list(page = 1, pageSize = 20): Promise<PaginatedResponse<Evidence>> {
    const client = getApiClient();
    const res = await client.get<{
      data: Evidence[];
      total: number;
      page: number;
      page_size: number;
      has_more: boolean;
    }>("/api/v1/evidence", { page, page_size: pageSize });
    return {
      data: res.data.data,
      total: res.data.total,
      page: res.data.page,
      pageSize: res.data.page_size,
      hasMore: res.data.has_more,
    };
  },

  async getById(id: string): Promise<Evidence | null> {
    const client = getApiClient();
    try {
      const res = await client.get<Evidence>(`/api/v1/evidence/${id}`);
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },

  async getByExperiment(experimentId: string): Promise<Evidence[]> {
    const client = getApiClient();
    const res = await client.get<{ data: Evidence[] }>("/api/v1/evidence", {
      experiment_id: experimentId,
      page_size: 1000,
    });
    return res.data.data;
  },
};

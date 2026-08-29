/**
 * Backend Adapter – Experiments
 *
 * Expected Python API contract:
 *   GET /api/v1/experiments?page=1&page_size=20
 *       → { data: Experiment[], total, page, page_size, has_more }
 *   GET /api/v1/experiments/:id
 *       → Experiment | 404
 *   GET /api/v1/experiments/recent?limit=5
 *       → Experiment[]
 */

import type { ExperimentsAdapter } from "../types";
import { getApiClient } from "../../client";
import type { Experiment, PaginatedResponse } from "@/types";

export const experimentsBackendAdapter: ExperimentsAdapter = {
  async list(page = 1, pageSize = 20): Promise<PaginatedResponse<Experiment>> {
    const client = getApiClient();
    const res = await client.get<{
      data: Experiment[];
      total: number;
      page: number;
      page_size: number;
      has_more: boolean;
    }>("/api/v1/experiments", { page, page_size: pageSize });
    return {
      data: res.data.data,
      total: res.data.total,
      page: res.data.page,
      pageSize: res.data.page_size,
      hasMore: res.data.has_more,
    };
  },

  async getById(id: string): Promise<Experiment | null> {
    const client = getApiClient();
    try {
      const res = await client.get<Experiment>(`/api/v1/experiments/${id}`);
      return res.data;
    } catch (err: unknown) {
      const { QuantLabApiError } = await import("../../errors");
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },

  async getRecent(limit = 5): Promise<Experiment[]> {
    const client = getApiClient();
    const res = await client.get<Experiment[]>("/api/v1/experiments/recent", {
      limit,
    });
    return res.data;
  },
};

/**
 * Backend Adapter – Knowledge
 *
 * Expected Python API contract:
 *   GET /api/v1/knowledge?page=1&page_size=20
 *   GET /api/v1/knowledge/:id
 */

import type { KnowledgeAdapter } from "../types";
import { getApiClient } from "../../client";
import { QuantLabApiError } from "../../errors";
import type { Knowledge, PaginatedResponse } from "@/types";

export const knowledgeBackendAdapter: KnowledgeAdapter = {
  async list(page = 1, pageSize = 20): Promise<PaginatedResponse<Knowledge>> {
    const client = getApiClient();
    const res = await client.get<{
      data: Knowledge[];
      total: number;
      page: number;
      page_size: number;
      has_more: boolean;
    }>("/api/v1/knowledge", { page, page_size: pageSize });
    return {
      data: res.data.data,
      total: res.data.total,
      page: res.data.page,
      pageSize: res.data.page_size,
      hasMore: res.data.has_more,
    };
  },

  async getById(id: string): Promise<Knowledge | null> {
    const client = getApiClient();
    try {
      const res = await client.get<Knowledge>(`/api/v1/knowledge/${id}`);
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
};

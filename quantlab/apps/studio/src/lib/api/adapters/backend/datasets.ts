/**
 * Backend Adapter – Datasets
 *
 * Expected Python API contract:
 *   GET /api/v1/datasets?page=1&page_size=20
 *   GET /api/v1/datasets/:id
 */

import type { DatasetsAdapter } from "../types";
import { getApiClient } from "../../client";
import { QuantLabApiError } from "../../errors";
import type { Dataset, PaginatedResponse } from "@/types";

export const datasetsBackendAdapter: DatasetsAdapter = {
  async list(page = 1, pageSize = 20): Promise<PaginatedResponse<Dataset>> {
    const client = getApiClient();
    const res = await client.get<{
      data: Dataset[];
      total: number;
      page: number;
      page_size: number;
      has_more: boolean;
    }>("/api/v1/datasets", { page, page_size: pageSize });
    return {
      data: res.data.data,
      total: res.data.total,
      page: res.data.page,
      pageSize: res.data.page_size,
      hasMore: res.data.has_more,
    };
  },

  async getById(id: string): Promise<Dataset | null> {
    const client = getApiClient();
    try {
      const res = await client.get<Dataset>(`/api/v1/datasets/${id}`);
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
};

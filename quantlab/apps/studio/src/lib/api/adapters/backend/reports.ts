/**
 * Backend Adapter – Reports
 *
 * Expected Python API contract:
 *   GET /api/v1/reports?page=1&page_size=20
 *   GET /api/v1/reports/:id
 */

import type { ReportsAdapter } from "../types";
import { getApiClient } from "../../client";
import { QuantLabApiError } from "../../errors";
import type { Report, PaginatedResponse } from "@/types";

export const reportsBackendAdapter: ReportsAdapter = {
  async list(page = 1, pageSize = 20): Promise<PaginatedResponse<Report>> {
    const client = getApiClient();
    const res = await client.get<{
      data: Report[];
      total: number;
      page: number;
      page_size: number;
      has_more: boolean;
    }>("/api/v1/reports", { page, page_size: pageSize });
    return {
      data: res.data.data,
      total: res.data.total,
      page: res.data.page,
      pageSize: res.data.page_size,
      hasMore: res.data.has_more,
    };
  },

  async getById(id: string): Promise<Report | null> {
    const client = getApiClient();
    try {
      const res = await client.get<Report>(`/api/v1/reports/${id}`);
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
};

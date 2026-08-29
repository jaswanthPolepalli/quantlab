/**
 * Backend Adapter – Validation
 *
 * Expected Python API contract:
 *   GET /api/v1/validations?page=1&page_size=20
 *   GET /api/v1/validations/:id
 *   GET /api/v1/validations?experiment_id=:id
 */

import type { ValidationAdapter } from "../types";
import { getApiClient } from "../../client";
import { QuantLabApiError } from "../../errors";
import type { Validation, PaginatedResponse } from "@/types";

export const validationBackendAdapter: ValidationAdapter = {
  async list(page = 1, pageSize = 20): Promise<PaginatedResponse<Validation>> {
    const client = getApiClient();
    const res = await client.get<{
      data: Validation[];
      total: number;
      page: number;
      page_size: number;
      has_more: boolean;
    }>("/api/v1/validations", { page, page_size: pageSize });
    return {
      data: res.data.data,
      total: res.data.total,
      page: res.data.page,
      pageSize: res.data.page_size,
      hasMore: res.data.has_more,
    };
  },

  async getById(id: string): Promise<Validation | null> {
    const client = getApiClient();
    try {
      const res = await client.get<Validation>(`/api/v1/validations/${id}`);
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },

  async getByExperiment(experimentId: string): Promise<Validation[]> {
    const client = getApiClient();
    const res = await client.get<{ data: Validation[] }>("/api/v1/validations", {
      experiment_id: experimentId,
      page_size: 1000,
    });
    return res.data.data;
  },
};

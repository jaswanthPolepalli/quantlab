/**
 * Domain API – Datasets
 */
import { datasetsAdapter } from "./adapters";
import { normaliseError } from "./errors";
import type { Dataset, PaginatedResponse } from "@/types";

export async function listDatasets(page = 1, pageSize = 20): Promise<PaginatedResponse<Dataset>> {
  const adapter = await datasetsAdapter();
  return adapter.list(page, pageSize).catch((e) => { throw normaliseError(e, "datasets.list"); });
}

export async function getDatasetById(id: string): Promise<Dataset | null> {
  const adapter = await datasetsAdapter();
  return adapter.getById(id).catch((e) => { throw normaliseError(e, "datasets.getById"); });
}

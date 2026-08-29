/**
 * Domain API – Validation
 */
import { validationAdapter } from "./adapters";
import { normaliseError } from "./errors";
import type { Validation, PaginatedResponse } from "@/types";

export async function listValidations(page = 1, pageSize = 20): Promise<PaginatedResponse<Validation>> {
  const adapter = await validationAdapter();
  return adapter.list(page, pageSize).catch((e) => { throw normaliseError(e, "validation.list"); });
}

export async function getValidationById(id: string): Promise<Validation | null> {
  const adapter = await validationAdapter();
  return adapter.getById(id).catch((e) => { throw normaliseError(e, "validation.getById"); });
}

export async function getValidationsByExperiment(experimentId: string): Promise<Validation[]> {
  const adapter = await validationAdapter();
  return adapter.getByExperiment(experimentId).catch((e) => { throw normaliseError(e, "validation.getByExperiment"); });
}

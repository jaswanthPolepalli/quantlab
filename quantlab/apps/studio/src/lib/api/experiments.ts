/**
 * Domain API – Experiments
 * Components import from here, never from adapters directly.
 */
import { experimentsAdapter } from "./adapters";
import { normaliseError } from "./errors";
import type { Experiment, PaginatedResponse } from "@/types";

export async function listExperiments(
  page = 1,
  pageSize = 20
): Promise<PaginatedResponse<Experiment>> {
  const adapter = await experimentsAdapter();
  return adapter.list(page, pageSize).catch((e) => { throw normaliseError(e, "experiments.list"); });
}

export async function getExperimentById(id: string): Promise<Experiment | null> {
  const adapter = await experimentsAdapter();
  return adapter.getById(id).catch((e) => { throw normaliseError(e, "experiments.getById"); });
}

export async function getRecentExperiments(limit = 5): Promise<Experiment[]> {
  const adapter = await experimentsAdapter();
  return adapter.getRecent(limit).catch((e) => { throw normaliseError(e, "experiments.getRecent"); });
}

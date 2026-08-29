/**
 * Domain API – Evidence
 */
import { evidenceAdapter } from "./adapters";
import { normaliseError } from "./errors";
import type { Evidence, PaginatedResponse } from "@/types";

export async function listEvidence(page = 1, pageSize = 20): Promise<PaginatedResponse<Evidence>> {
  const adapter = await evidenceAdapter();
  return adapter.list(page, pageSize).catch((e) => { throw normaliseError(e, "evidence.list"); });
}

export async function getEvidenceById(id: string): Promise<Evidence | null> {
  const adapter = await evidenceAdapter();
  return adapter.getById(id).catch((e) => { throw normaliseError(e, "evidence.getById"); });
}

export async function getEvidenceByExperiment(experimentId: string): Promise<Evidence[]> {
  const adapter = await evidenceAdapter();
  return adapter.getByExperiment(experimentId).catch((e) => { throw normaliseError(e, "evidence.getByExperiment"); });
}

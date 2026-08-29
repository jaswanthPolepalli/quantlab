import type { EvidenceAdapter } from "../types";
import { evidenceService } from "@/lib/mock/services";

export const evidenceAdapter: EvidenceAdapter = {
  list: (page, pageSize) => evidenceService.list(page, pageSize),
  getById: (id) => evidenceService.getById(id),
  getByExperiment: (experimentId) => evidenceService.getByExperiment(experimentId),
};

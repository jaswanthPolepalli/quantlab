import type { ValidationAdapter } from "../types";
import { validationService } from "@/lib/mock/services";

export const validationAdapter: ValidationAdapter = {
  list: (page, pageSize) => validationService.list(page, pageSize),
  getById: (id) => validationService.getById(id),
  getByExperiment: (experimentId) => validationService.getByExperiment(experimentId),
};

import type { DatasetsAdapter } from "../types";
import { datasetService } from "@/lib/mock/services";

export const datasetsAdapter: DatasetsAdapter = {
  list: (page, pageSize) => datasetService.list(page, pageSize),
  getById: (id) => datasetService.getById(id),
};

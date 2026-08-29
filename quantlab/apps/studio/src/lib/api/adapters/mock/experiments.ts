import type { ExperimentsAdapter } from "../types";
import { experimentService } from "@/lib/mock/services";

export const experimentsAdapter: ExperimentsAdapter = {
  list: (page, pageSize) => experimentService.list(page, pageSize),
  getById: (id) => experimentService.getById(id),
  getRecent: (limit) => experimentService.getRecent(limit),
};

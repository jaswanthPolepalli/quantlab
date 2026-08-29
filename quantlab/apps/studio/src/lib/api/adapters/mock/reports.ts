import type { ReportsAdapter } from "../types";
import { reportService } from "@/lib/mock/services";

export const reportsAdapter: ReportsAdapter = {
  list: (page, pageSize) => reportService.list(page, pageSize),
  getById: (id) => reportService.getById(id),
};

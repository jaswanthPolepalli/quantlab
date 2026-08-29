import type { DashboardAdapter } from "../types";
import { dashboardService } from "@/lib/mock/services";

export const dashboardAdapter: DashboardAdapter = {
  getStats: () => dashboardService.getStats(),
  getResearchProgress: () => dashboardService.getResearchProgress(),
  getValidationStatus: () => dashboardService.getValidationStatus(),
  getEvidenceSummary: () => dashboardService.getEvidenceSummary(),
  getKnowledgeGrowth: () => dashboardService.getKnowledgeGrowth(),
};

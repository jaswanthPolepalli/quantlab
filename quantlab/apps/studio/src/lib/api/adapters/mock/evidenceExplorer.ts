import type { EvidenceExplorerAdapter } from "../types";
import { evidenceExplorerService } from "@/lib/mock/services.evidence";

export const evidenceExplorerAdapter: EvidenceExplorerAdapter = {
  list: (page, pageSize, filters, sort) =>
    evidenceExplorerService.list(page, pageSize, filters, sort),
  getById: (id) => evidenceExplorerService.getById(id),
  getByIds: (ids) => evidenceExplorerService.getByIds(ids),
  getRelationships: (evidenceId) => evidenceExplorerService.getRelationships(evidenceId),
  getAllRelationships: () => evidenceExplorerService.getAllRelationships(),
  getGraphData: (focusIds) => evidenceExplorerService.getGraphData(focusIds),
  getTimeline: (filters) => evidenceExplorerService.getTimeline(filters),
  getStats: () => evidenceExplorerService.getStats(),
  getFilterOptions: () => evidenceExplorerService.getFilterOptions(),
  compare: (ids) => evidenceExplorerService.compare(ids),
  search: (query, limit) => evidenceExplorerService.search(query, limit),
};

import type { KnowledgeExplorerAdapter } from "../types";
import {
  knowledgeExplorerService,
  hypothesisService,
  researchProgramService,
  graphService,
  contradictionService,
  knowledgeChartsService,
  savedViewService,
} from "@/lib/mock/services.knowledge";

export const knowledgeExplorerAdapter: KnowledgeExplorerAdapter = {
  listKnowledge: (filters, page, pageSize) =>
    knowledgeExplorerService.list(filters, page, pageSize),
  getKnowledgeById: (id) => knowledgeExplorerService.getById(id),
  getAllTags: () => knowledgeExplorerService.getAllTags(),
  getSummaryStats: () => knowledgeExplorerService.getSummaryStats(),

  listHypotheses: (filters, page, pageSize) =>
    hypothesisService.list(filters, page, pageSize),
  getHypothesisById: (id) => hypothesisService.getById(id),
  getHypothesesByKnowledge: (knowledgeId) =>
    hypothesisService.getByKnowledge(knowledgeId),

  listPrograms: () => researchProgramService.list(),
  getProgramById: (id) => researchProgramService.getById(id),

  getGraph: () => graphService.getGraph(),
  getGraphNeighbors: (nodeId) => graphService.getNeighbors(nodeId),

  listContradictions: (filters) => contradictionService.list(filters),
  getContradictionById: (id) => contradictionService.getById(id),

  getConfidenceTrends: () => knowledgeChartsService.getConfidenceTrends(),
  getKnowledgeGrowth: () => knowledgeChartsService.getKnowledgeGrowth(),
  getEvidenceContribution: () => knowledgeChartsService.getEvidenceContribution(),
  getValidationOutcomes: () => knowledgeChartsService.getValidationOutcomes(),
  getProgramConfidence: () => knowledgeChartsService.getProgramConfidence(),

  listSavedViews: () => savedViewService.list(),
};

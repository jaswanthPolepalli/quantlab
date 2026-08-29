import type { ResearchAdapter } from "../types";
import {
  hypothesisService,
  experimentConfigService,
  qualificationService,
  executionService,
  evidenceReviewService,
  validationReviewService,
  researchReportService,
} from "@/lib/mock/services.research";
import { activityService } from "@/lib/mock/services";

export const researchAdapter: ResearchAdapter = {
  // ── Hypothesis ──────────────────────────────────────────────────────────────
  listHypotheses: () => hypothesisService.list(),
  getHypothesisById: (id) => hypothesisService.getById(id),
  createHypothesis: (data) => hypothesisService.create(data),
  updateHypothesis: (id, data) => hypothesisService.update(id, data),
  saveDraftHypothesis: (id, data) => hypothesisService.saveDraft(id, data),

  // ── Experiment Config ───────────────────────────────────────────────────────
  getExperimentConfigForHypothesis: (hypothesisId) =>
    experimentConfigService.getForHypothesis(hypothesisId),
  getExperimentConfigById: (id) => experimentConfigService.getById(id),
  createExperimentConfig: (data) => experimentConfigService.create(data),
  updateExperimentConfig: (id, data) => experimentConfigService.update(id, data),
  getExecutionEstimate: (configId) =>
    experimentConfigService.getExecutionEstimate(configId),
  getAvailableFeatures: () => experimentConfigService.getAvailableFeatures(),
  getDefaultParameters: () => experimentConfigService.getDefaultParameters(),

  // ── Qualification ───────────────────────────────────────────────────────────
  getQualificationForConfig: (configId) =>
    qualificationService.getForConfig(configId),
  runQualification: (configId) => qualificationService.runQualification(configId),
  approveQualification: (id, reviewerId) =>
    qualificationService.approve(id, reviewerId),
  rejectQualification: (id, reviewerId, reason) =>
    qualificationService.reject(id, reviewerId, reason),

  // ── Execution ───────────────────────────────────────────────────────────────
  getExecutionById: (id) => executionService.getById(id),
  getExecutionForConfig: (configId) => executionService.getForConfig(configId),
  runLiveExecution: (configId, onUpdate, onLog) =>
    executionService.runLive(configId, onUpdate, onLog),

  // ── Evidence Review ─────────────────────────────────────────────────────────
  getEvidenceReviewById: (id) => evidenceReviewService.getByEvidenceId(id),
  getEvidenceReviewByEvidenceId: (evidenceId) =>
    evidenceReviewService.getByEvidenceId(evidenceId),
  listEvidenceReviews: () => evidenceReviewService.list(),
  approveEvidenceReview: (id, notes) => evidenceReviewService.approve(id, notes),

  // ── Validation Review ───────────────────────────────────────────────────────
  getValidationReviewForExperiment: (experimentId) =>
    validationReviewService.getForExperiment(experimentId),
  approveValidationReview: (id, notes) => validationReviewService.approve(id, notes),
  rejectValidationReview: (id, notes) => validationReviewService.reject(id, notes),

  // ── Reports ─────────────────────────────────────────────────────────────────
  listReports: () => researchReportService.list(),
  getReportById: (id) => researchReportService.getById(id),
  getReportForExperiment: (experimentId) =>
    researchReportService.getForExperiment(experimentId),
  createReport: (data) => researchReportService.create(data),
  publishReport: (id) => researchReportService.publish(id),
  exportReportMarkdown: (id) => researchReportService.exportMarkdown(id),

  // ── Activity ────────────────────────────────────────────────────────────────
  getRecentActivity: (limit) => activityService.getRecent(limit),
};

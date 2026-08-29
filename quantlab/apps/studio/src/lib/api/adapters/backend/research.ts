/**
 * Backend Adapter – Research Journey
 *
 * Expected Python API contract (all under /api/v1/research):
 *   GET    /hypotheses
 *   GET    /hypotheses/:id
 *   POST   /hypotheses
 *   PATCH  /hypotheses/:id
 *   GET    /experiment-configs?hypothesis_id=:id
 *   GET    /experiment-configs/:id
 *   POST   /experiment-configs
 *   PATCH  /experiment-configs/:id
 *   GET    /experiment-configs/:id/estimate
 *   GET    /features
 *   GET    /parameters
 *   GET    /qualifications?config_id=:id
 *   POST   /qualifications/:id/approve
 *   POST   /qualifications/:id/reject
 *   GET    /executions/:id
 *   GET    /executions?config_id=:id
 *   POST   /executions/run
 *   GET    /evidence-reviews
 *   GET    /evidence-reviews/by-evidence/:evidenceId
 *   POST   /evidence-reviews/:id/approve
 *   GET    /validation-reviews?experiment_id=:id
 *   POST   /validation-reviews/:id/approve
 *   POST   /validation-reviews/:id/reject
 *   GET    /reports
 *   GET    /reports/:id
 *   GET    /reports?experiment_id=:id
 *   POST   /reports
 *   POST   /reports/:id/publish
 *   GET    /reports/:id/export
 *   GET    /activity?limit=:n
 */

import type { ResearchAdapter } from "../types";
import { getApiClient } from "../../client";
import { QuantLabApiError } from "../../errors";
import type {
  Hypothesis,
  ExperimentConfig,
  DatasetQualification,
  ExperimentExecution,
  EvidenceReview,
  ValidationReview,
  ResearchReport,
  LogEntry,
  FeatureConfig,
  ExperimentParameter,
} from "@/types/research";
import type { ActivityItem } from "@/types";

const BASE = "/api/v1/research";

// Silence 404 and return null
async function getOrNull<T>(path: string): Promise<T | null> {
  try {
    const res = await getApiClient().get<T>(path);
    return res.data;
  } catch (err) {
    if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
    throw err;
  }
}

export const researchBackendAdapter: ResearchAdapter = {
  // ── Hypothesis ──────────────────────────────────────────────────────────────
  async listHypotheses(): Promise<Hypothesis[]> {
    const res = await getApiClient().get<Hypothesis[]>(`${BASE}/hypotheses`);
    return res.data;
  },
  getHypothesisById: (id) => getOrNull<Hypothesis>(`${BASE}/hypotheses/${id}`),
  async createHypothesis(data: Partial<Hypothesis>): Promise<Hypothesis> {
    const res = await getApiClient().post<Hypothesis>(`${BASE}/hypotheses`, data);
    return res.data;
  },
  async updateHypothesis(id: string, data: Partial<Hypothesis>): Promise<Hypothesis | null> {
    try {
      const res = await getApiClient().patch<Hypothesis>(`${BASE}/hypotheses/${id}`, data);
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
  async saveDraftHypothesis(id: string, data: Partial<Hypothesis>): Promise<Hypothesis | null> {
    return researchBackendAdapter.updateHypothesis(id, { ...data, status: "draft" });
  },

  // ── Experiment Config ───────────────────────────────────────────────────────
  async getExperimentConfigForHypothesis(hypothesisId: string): Promise<ExperimentConfig | null> {
    try {
      const res = await getApiClient().get<{ data: ExperimentConfig[] }>(
        `${BASE}/experiment-configs`,
        { hypothesis_id: hypothesisId, page_size: 1 }
      );
      return res.data.data[0] ?? null;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
  getExperimentConfigById: (id) =>
    getOrNull<ExperimentConfig>(`${BASE}/experiment-configs/${id}`),
  async createExperimentConfig(data: Partial<ExperimentConfig>): Promise<ExperimentConfig> {
    const res = await getApiClient().post<ExperimentConfig>(
      `${BASE}/experiment-configs`,
      data
    );
    return res.data;
  },
  async updateExperimentConfig(id: string, data: Partial<ExperimentConfig>): Promise<ExperimentConfig | null> {
    try {
      const res = await getApiClient().patch<ExperimentConfig>(
        `${BASE}/experiment-configs/${id}`,
        data
      );
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
  async getExecutionEstimate(configId: string) {
    const res = await getApiClient().get<{
      durationMinutes: number;
      resourceUnits: number;
      confidence: "low" | "medium" | "high";
      warnings: string[];
    }>(`${BASE}/experiment-configs/${configId}/estimate`);
    return res.data;
  },
  async getAvailableFeatures(): Promise<FeatureConfig[]> {
    const res = await getApiClient().get<FeatureConfig[]>(`${BASE}/features`);
    return res.data;
  },
  async getDefaultParameters(): Promise<ExperimentParameter[]> {
    const res = await getApiClient().get<ExperimentParameter[]>(`${BASE}/parameters`);
    return res.data;
  },

  // ── Qualification ───────────────────────────────────────────────────────────
  async getQualificationForConfig(configId: string): Promise<DatasetQualification | null> {
    try {
      const res = await getApiClient().get<{ data: DatasetQualification[] }>(
        `${BASE}/qualifications`,
        { config_id: configId, page_size: 1 }
      );
      return res.data.data[0] ?? null;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
  async runQualification(configId: string): Promise<DatasetQualification> {
    const res = await getApiClient().post<DatasetQualification>(
      `${BASE}/qualifications/run`,
      { config_id: configId }
    );
    return res.data;
  },
  async approveQualification(id: string, reviewerId: string): Promise<DatasetQualification | null> {
    try {
      const res = await getApiClient().post<DatasetQualification>(
        `${BASE}/qualifications/${id}/approve`,
        { reviewer_id: reviewerId }
      );
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
  async rejectQualification(id: string, reviewerId: string, reason: string): Promise<DatasetQualification | null> {
    try {
      const res = await getApiClient().post<DatasetQualification>(
        `${BASE}/qualifications/${id}/reject`,
        { reviewer_id: reviewerId, reason }
      );
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },

  // ── Execution ───────────────────────────────────────────────────────────────
  getExecutionById: (id) => getOrNull<ExperimentExecution>(`${BASE}/executions/${id}`),
  async getExecutionForConfig(configId: string): Promise<ExperimentExecution | null> {
    try {
      const res = await getApiClient().get<{ data: ExperimentExecution[] }>(
        `${BASE}/executions`,
        { config_id: configId, page_size: 1 }
      );
      return res.data.data[0] ?? null;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
  async runLiveExecution(
    configId: string,
    onUpdate: (exec: ExperimentExecution) => void,
    onLog: (entry: LogEntry) => void
  ): Promise<ExperimentExecution> {
    // Backend streams execution over SSE or long-polling.
    // This stub initiates the run and polls until completion.
    const res = await getApiClient().post<{ executionId: string }>(
      `${BASE}/executions/run`,
      { config_id: configId }
    );
    const { executionId } = res.data;

    // Poll at 2-second intervals until done
    let exec: ExperimentExecution | null = null;
    while (true) {
      await new Promise((r) => setTimeout(r, 2_000));
      exec = await researchBackendAdapter.getExecutionById(executionId);
      if (!exec) break;
      onUpdate(exec);
      // Emit any new log entries (backend returns full log array)
      for (const entry of exec.logs) onLog(entry);
      if (exec.status === "completed" || exec.status === "failed") break;
    }
    if (!exec) throw new QuantLabApiError({ code: "NOT_FOUND", message: "Execution not found" });
    return exec;
  },

  // ── Evidence Review ─────────────────────────────────────────────────────────
  async getEvidenceReviewById(id: string): Promise<EvidenceReview | null> {
    return getOrNull<EvidenceReview>(`${BASE}/evidence-reviews/${id}`);
  },
  async getEvidenceReviewByEvidenceId(evidenceId: string): Promise<EvidenceReview | null> {
    return getOrNull<EvidenceReview>(`${BASE}/evidence-reviews/by-evidence/${evidenceId}`);
  },
  async listEvidenceReviews(): Promise<EvidenceReview[]> {
    const res = await getApiClient().get<EvidenceReview[]>(`${BASE}/evidence-reviews`);
    return res.data;
  },
  async approveEvidenceReview(id: string, notes: string): Promise<EvidenceReview | null> {
    try {
      const res = await getApiClient().post<EvidenceReview>(
        `${BASE}/evidence-reviews/${id}/approve`,
        { notes }
      );
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },

  // ── Validation Review ───────────────────────────────────────────────────────
  async getValidationReviewForExperiment(experimentId: string): Promise<ValidationReview | null> {
    try {
      const res = await getApiClient().get<{ data: ValidationReview[] }>(
        `${BASE}/validation-reviews`,
        { experiment_id: experimentId, page_size: 1 }
      );
      return res.data.data[0] ?? null;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
  async approveValidationReview(id: string, notes: string): Promise<ValidationReview | null> {
    try {
      const res = await getApiClient().post<ValidationReview>(
        `${BASE}/validation-reviews/${id}/approve`,
        { notes }
      );
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
  async rejectValidationReview(id: string, notes: string): Promise<ValidationReview | null> {
    try {
      const res = await getApiClient().post<ValidationReview>(
        `${BASE}/validation-reviews/${id}/reject`,
        { notes }
      );
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },

  // ── Reports ─────────────────────────────────────────────────────────────────
  async listReports(): Promise<ResearchReport[]> {
    const res = await getApiClient().get<ResearchReport[]>(`${BASE}/reports`);
    return res.data;
  },
  getReportById: (id) => getOrNull<ResearchReport>(`${BASE}/reports/${id}`),
  async getReportForExperiment(experimentId: string): Promise<ResearchReport | null> {
    try {
      const res = await getApiClient().get<{ data: ResearchReport[] }>(
        `${BASE}/reports`,
        { experiment_id: experimentId, page_size: 1 }
      );
      return res.data.data[0] ?? null;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
  async createReport(data: Partial<ResearchReport>): Promise<ResearchReport> {
    const res = await getApiClient().post<ResearchReport>(`${BASE}/reports`, data);
    return res.data;
  },
  async publishReport(id: string): Promise<ResearchReport | null> {
    try {
      const res = await getApiClient().post<ResearchReport>(
        `${BASE}/reports/${id}/publish`,
        {}
      );
      return res.data;
    } catch (err) {
      if (err instanceof QuantLabApiError && err.code === "NOT_FOUND") return null;
      throw err;
    }
  },
  async exportReportMarkdown(id: string): Promise<string> {
    const res = await getApiClient().get<string>(`${BASE}/reports/${id}/export`);
    return res.data;
  },

  // ── Activity ────────────────────────────────────────────────────────────────
  async getRecentActivity(limit = 12): Promise<ActivityItem[]> {
    const res = await getApiClient().get<ActivityItem[]>(`${BASE}/activity`, { limit });
    return res.data;
  },
};

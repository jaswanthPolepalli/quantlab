/**
 * Mock API services — simulates realistic network latency and paginated responses.
 * All functions return Promises matching a realistic REST/GraphQL contract.
 */

import type {
  Experiment,
  Evidence,
  Knowledge,
  Validation,
  Dataset,
  Report,
  ActivityItem,
  DashboardStats,
  ResearchProgress,
  PaginatedResponse,
} from "@/types";

import {
  MOCK_EXPERIMENTS,
  MOCK_EVIDENCE,
  MOCK_KNOWLEDGE,
  MOCK_VALIDATIONS,
  MOCK_DATASETS,
  MOCK_REPORTS,
  MOCK_ACTIVITY,
  MOCK_DASHBOARD_STATS,
  MOCK_RESEARCH_PROGRESS,
  MOCK_VALIDATION_STATUS,
  MOCK_EVIDENCE_SUMMARY,
  MOCK_KNOWLEDGE_GROWTH,
  MOCK_NOTIFICATIONS,
} from "./index";

import type { Notification } from "@/types";

const delay = (ms: number) =>
  new Promise<void>((resolve) => setTimeout(resolve, ms));

const randomLatency = (min = 120, max = 480) =>
  delay(Math.floor(Math.random() * (max - min) + min));

function paginate<T>(
  data: T[],
  page = 1,
  pageSize = 20
): PaginatedResponse<T> {
  const start = (page - 1) * pageSize;
  const end = start + pageSize;
  const slice = data.slice(start, end);
  return {
    data: slice,
    total: data.length,
    page,
    pageSize,
    hasMore: end < data.length,
  };
}

// ── Experiments ──────────────────────────────────────────────────────────────

export const experimentService = {
  async list(page = 1, pageSize = 20): Promise<PaginatedResponse<Experiment>> {
    await randomLatency();
    return paginate(MOCK_EXPERIMENTS, page, pageSize);
  },

  async getById(id: string): Promise<Experiment | null> {
    await randomLatency(80, 200);
    return MOCK_EXPERIMENTS.find((e) => e.id === id) ?? null;
  },

  async getRecent(limit = 5): Promise<Experiment[]> {
    await randomLatency(80, 200);
    return [...MOCK_EXPERIMENTS]
      .sort(
        (a, b) =>
          new Date(b.updatedAt).getTime() - new Date(a.updatedAt).getTime()
      )
      .slice(0, limit);
  },
};

// ── Evidence ────────────────────────────────────────────────────────────────

export const evidenceService = {
  async list(page = 1, pageSize = 20): Promise<PaginatedResponse<Evidence>> {
    await randomLatency();
    return paginate(MOCK_EVIDENCE, page, pageSize);
  },

  async getById(id: string): Promise<Evidence | null> {
    await randomLatency(80, 200);
    return MOCK_EVIDENCE.find((e) => e.id === id) ?? null;
  },

  async getByExperiment(experimentId: string): Promise<Evidence[]> {
    await randomLatency(80, 200);
    return MOCK_EVIDENCE.filter((e) => e.experimentId === experimentId);
  },
};

// ── Knowledge ────────────────────────────────────────────────────────────────

export const knowledgeService = {
  async list(page = 1, pageSize = 20): Promise<PaginatedResponse<Knowledge>> {
    await randomLatency();
    return paginate(MOCK_KNOWLEDGE, page, pageSize);
  },

  async getById(id: string): Promise<Knowledge | null> {
    await randomLatency(80, 200);
    return MOCK_KNOWLEDGE.find((k) => k.id === id) ?? null;
  },
};

// ── Validations ──────────────────────────────────────────────────────────────

export const validationService = {
  async list(
    page = 1,
    pageSize = 20
  ): Promise<PaginatedResponse<Validation>> {
    await randomLatency();
    return paginate(MOCK_VALIDATIONS, page, pageSize);
  },

  async getById(id: string): Promise<Validation | null> {
    await randomLatency(80, 200);
    return MOCK_VALIDATIONS.find((v) => v.id === id) ?? null;
  },

  async getByExperiment(experimentId: string): Promise<Validation[]> {
    await randomLatency(80, 200);
    return MOCK_VALIDATIONS.filter((v) => v.experimentId === experimentId);
  },
};

// ── Datasets ────────────────────────────────────────────────────────────────

export const datasetService = {
  async list(page = 1, pageSize = 20): Promise<PaginatedResponse<Dataset>> {
    await randomLatency();
    return paginate(MOCK_DATASETS, page, pageSize);
  },

  async getById(id: string): Promise<Dataset | null> {
    await randomLatency(80, 200);
    return MOCK_DATASETS.find((d) => d.id === id) ?? null;
  },
};

// ── Reports ──────────────────────────────────────────────────────────────────

export const reportService = {
  async list(page = 1, pageSize = 20): Promise<PaginatedResponse<Report>> {
    await randomLatency();
    return paginate(MOCK_REPORTS, page, pageSize);
  },

  async getById(id: string): Promise<Report | null> {
    await randomLatency(80, 200);
    return MOCK_REPORTS.find((r) => r.id === id) ?? null;
  },
};

// ── Activity ─────────────────────────────────────────────────────────────────

export const activityService = {
  async getRecent(limit = 12): Promise<ActivityItem[]> {
    await randomLatency(80, 200);
    return [...MOCK_ACTIVITY]
      .sort(
        (a, b) =>
          new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()
      )
      .slice(0, limit);
  },
};

// ── Dashboard ────────────────────────────────────────────────────────────────

export const dashboardService = {
  async getStats(): Promise<DashboardStats> {
    await randomLatency(100, 300);
    return MOCK_DASHBOARD_STATS;
  },

  async getResearchProgress(): Promise<ResearchProgress[]> {
    await randomLatency(150, 350);
    return MOCK_RESEARCH_PROGRESS;
  },

  async getValidationStatus(): Promise<typeof MOCK_VALIDATION_STATUS> {
    await randomLatency(100, 250);
    return MOCK_VALIDATION_STATUS;
  },

  async getEvidenceSummary(): Promise<typeof MOCK_EVIDENCE_SUMMARY> {
    await randomLatency(100, 250);
    return MOCK_EVIDENCE_SUMMARY;
  },

  async getKnowledgeGrowth(): Promise<typeof MOCK_KNOWLEDGE_GROWTH> {
    await randomLatency(150, 350);
    return MOCK_KNOWLEDGE_GROWTH;
  },
};

// ── Notifications ─────────────────────────────────────────────────────────────

export const notificationService = {
  async getAll(): Promise<Notification[]> {
    await randomLatency(80, 200);
    return MOCK_NOTIFICATIONS;
  },
};

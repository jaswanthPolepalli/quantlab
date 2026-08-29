/**
 * Adapter Interface Contracts
 *
 * Every adapter (mock / backend) must implement these interfaces.
 * The UI layer is coded against these contracts only.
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
  Notification,
  PaginatedResponse,
} from "@/types";

import type {
  RichEvidence,
  EvidenceFilters,
  EvidenceSort,
  EvidenceRelationship,
  TimelineEvent,
  GraphNode,
  GraphEdge,
} from "@/types/evidence";

import type {
  KnowledgeEntity,
  KnowledgeHypothesis,
  ResearchProgram,
  KnowledgeGraph,
  Contradiction,
  KnowledgeFilters,
  KnowledgeListResponse,
  KnowledgeDetailResponse,
  SavedView,
} from "@/types/knowledge";

import type {
  Hypothesis,
  ExperimentConfig,
  DatasetQualification,
  ExperimentExecution,
  EvidenceReview,
  ValidationReview,
  ResearchReport,
  LogEntry,
} from "@/types/research";

// ── Experiments ───────────────────────────────────────────────────────────────

export interface ExperimentsAdapter {
  list(page?: number, pageSize?: number): Promise<PaginatedResponse<Experiment>>;
  getById(id: string): Promise<Experiment | null>;
  getRecent(limit?: number): Promise<Experiment[]>;
}

// ── Evidence ──────────────────────────────────────────────────────────────────

export interface EvidenceAdapter {
  list(page?: number, pageSize?: number): Promise<PaginatedResponse<Evidence>>;
  getById(id: string): Promise<Evidence | null>;
  getByExperiment(experimentId: string): Promise<Evidence[]>;
}

// ── Knowledge ─────────────────────────────────────────────────────────────────

export interface KnowledgeAdapter {
  list(page?: number, pageSize?: number): Promise<PaginatedResponse<Knowledge>>;
  getById(id: string): Promise<Knowledge | null>;
}

// ── Validation ────────────────────────────────────────────────────────────────

export interface ValidationAdapter {
  list(page?: number, pageSize?: number): Promise<PaginatedResponse<Validation>>;
  getById(id: string): Promise<Validation | null>;
  getByExperiment(experimentId: string): Promise<Validation[]>;
}

// ── Datasets ──────────────────────────────────────────────────────────────────

export interface DatasetsAdapter {
  list(page?: number, pageSize?: number): Promise<PaginatedResponse<Dataset>>;
  getById(id: string): Promise<Dataset | null>;
}

// ── Reports ───────────────────────────────────────────────────────────────────

export interface ReportsAdapter {
  list(page?: number, pageSize?: number): Promise<PaginatedResponse<Report>>;
  getById(id: string): Promise<Report | null>;
}

// ── Dashboard ─────────────────────────────────────────────────────────────────

export interface ValidationStatusPoint {
  name: string;
  value: number;
  color: string;
}

export interface EvidenceSummaryPoint {
  month: string;
  quantitative: number;
  qualitative: number;
  statistical: number;
}

export interface KnowledgeGrowthPoint {
  month: string;
  established: number;
  theory: number;
  hypothesis: number;
}

export interface DashboardAdapter {
  getStats(): Promise<DashboardStats>;
  getResearchProgress(): Promise<ResearchProgress[]>;
  getValidationStatus(): Promise<ValidationStatusPoint[]>;
  getEvidenceSummary(): Promise<EvidenceSummaryPoint[]>;
  getKnowledgeGrowth(): Promise<KnowledgeGrowthPoint[]>;
}

// ── Activity ──────────────────────────────────────────────────────────────────

// (Absorbed into dashboard adapter for simplicity; if it grows, extract.)

// ── Notifications ─────────────────────────────────────────────────────────────

export interface NotificationsAdapter {
  getAll(): Promise<Notification[]>;
}

// ── Evidence Explorer ─────────────────────────────────────────────────────────

export interface EvidenceExplorerAdapter {
  list(
    page?: number,
    pageSize?: number,
    filters?: Partial<EvidenceFilters>,
    sort?: EvidenceSort
  ): Promise<PaginatedResponse<RichEvidence>>;
  getById(id: string): Promise<RichEvidence | null>;
  getByIds(ids: string[]): Promise<RichEvidence[]>;
  getRelationships(evidenceId: string): Promise<EvidenceRelationship[]>;
  getAllRelationships(): Promise<EvidenceRelationship[]>;
  getGraphData(focusIds?: string[]): Promise<{ nodes: GraphNode[]; edges: GraphEdge[] }>;
  getTimeline(filters?: Record<string, string | undefined>): Promise<TimelineEvent[]>;
  getStats(): Promise<{
    total: number;
    typeDistribution: Array<{ type: string; count: number; pct: number }>;
    growthByMonth: Array<{ month: string; count: number; cumulative: number }>;
    validationOutcomes: Array<{ status: string; count: number; pct: number }>;
    avgConfidence: number;
    relationshipCount: number;
  }>;
  getFilterOptions(): Promise<{
    researchPrograms: string[];
    hypotheses: Array<{ id: string; title: string; program: string }>;
    datasets: Array<{ id: string; name: string; source: string; startDate: string; endDate: string; rowCount: number }>;
    tags: string[];
    researchers: Array<{ id: string; name: string; email: string; role: string }>;
  }>;
  compare(ids: [string, ...string[]]): Promise<RichEvidence[]>;
  search(query: string, limit?: number): Promise<RichEvidence[]>;
}

// ── Knowledge Explorer ────────────────────────────────────────────────────────

export interface KnowledgeExplorerAdapter {
  listKnowledge(
    filters?: Partial<KnowledgeFilters>,
    page?: number,
    pageSize?: number
  ): Promise<KnowledgeListResponse>;
  getKnowledgeById(id: string): Promise<KnowledgeDetailResponse | null>;
  getAllTags(): Promise<string[]>;
  getSummaryStats(): Promise<{
    total: number;
    byStatus: { established: number; theory: number; hypothesis: number; refuted: number };
    avgConfidence: number;
    withContradictions: number;
  }>;
  listHypotheses(
    filters?: { query?: string; status?: string; researchProgramId?: string },
    page?: number,
    pageSize?: number
  ): Promise<PaginatedResponse<KnowledgeHypothesis>>;
  getHypothesisById(id: string): Promise<KnowledgeHypothesis | null>;
  getHypothesesByKnowledge(knowledgeId: string): Promise<KnowledgeHypothesis[]>;
  listPrograms(): Promise<ResearchProgram[]>;
  getProgramById(id: string): Promise<ResearchProgram | null>;
  getGraph(): Promise<KnowledgeGraph>;
  getGraphNeighbors(nodeId: string): Promise<{ nodeIds: string[]; edgeIds: string[] }>;
  listContradictions(filters?: {
    severity?: string;
    type?: string;
    status?: string;
  }): Promise<Contradiction[]>;
  getContradictionById(id: string): Promise<Contradiction | null>;
  getConfidenceTrends(): Promise<Array<{ id: string; title: string; data: Array<{ date: string; confidence: number }> }>>;
  getKnowledgeGrowth(): Promise<Array<{ month: string; established: number; theory: number; hypothesis: number; refuted: number; total: number }>>;
  getEvidenceContribution(): Promise<Array<{ name: string; value: number; color: string }>>;
  getValidationOutcomes(): Promise<Array<{ name: string; value: number; color: string }>>;
  getProgramConfidence(): Promise<Array<{ program: string; confidence: number; color: string }>>;
  listSavedViews(): Promise<SavedView[]>;
}

// ── Research Journey ──────────────────────────────────────────────────────────

export interface ResearchAdapter {
  listHypotheses(): Promise<Hypothesis[]>;
  getHypothesisById(id: string): Promise<Hypothesis | null>;
  createHypothesis(data: Partial<Hypothesis>): Promise<Hypothesis>;
  updateHypothesis(id: string, data: Partial<Hypothesis>): Promise<Hypothesis | null>;
  saveDraftHypothesis(id: string, data: Partial<Hypothesis>): Promise<Hypothesis | null>;

  getExperimentConfigForHypothesis(hypothesisId: string): Promise<ExperimentConfig | null>;
  getExperimentConfigById(id: string): Promise<ExperimentConfig | null>;
  createExperimentConfig(data: Partial<ExperimentConfig>): Promise<ExperimentConfig>;
  updateExperimentConfig(id: string, data: Partial<ExperimentConfig>): Promise<ExperimentConfig | null>;
  getExecutionEstimate(configId: string): Promise<{ durationMinutes: number; resourceUnits: number; confidence: "low" | "medium" | "high"; warnings: string[] }>;
  getAvailableFeatures(): Promise<import("@/types/research").FeatureConfig[]>;
  getDefaultParameters(): Promise<import("@/types/research").ExperimentParameter[]>;

  getQualificationForConfig(configId: string): Promise<DatasetQualification | null>;
  runQualification(configId: string): Promise<DatasetQualification>;
  approveQualification(id: string, reviewerId: string): Promise<DatasetQualification | null>;
  rejectQualification(id: string, reviewerId: string, reason: string): Promise<DatasetQualification | null>;

  getExecutionById(id: string): Promise<ExperimentExecution | null>;
  getExecutionForConfig(configId: string): Promise<ExperimentExecution | null>;
  runLiveExecution(
    configId: string,
    onUpdate: (exec: ExperimentExecution) => void,
    onLog: (entry: LogEntry) => void
  ): Promise<ExperimentExecution>;

  getEvidenceReviewById(id: string): Promise<EvidenceReview | null>;
  getEvidenceReviewByEvidenceId(evidenceId: string): Promise<EvidenceReview | null>;
  listEvidenceReviews(): Promise<EvidenceReview[]>;
  approveEvidenceReview(id: string, notes: string): Promise<EvidenceReview | null>;

  getValidationReviewForExperiment(experimentId: string): Promise<ValidationReview | null>;
  approveValidationReview(id: string, notes: string): Promise<ValidationReview | null>;
  rejectValidationReview(id: string, notes: string): Promise<ValidationReview | null>;

  listReports(): Promise<ResearchReport[]>;
  getReportById(id: string): Promise<ResearchReport | null>;
  getReportForExperiment(experimentId: string): Promise<ResearchReport | null>;
  createReport(data: Partial<ResearchReport>): Promise<ResearchReport>;
  publishReport(id: string): Promise<ResearchReport | null>;
  exportReportMarkdown(id: string): Promise<string>;

  getRecentActivity(limit?: number): Promise<ActivityItem[]>;
}

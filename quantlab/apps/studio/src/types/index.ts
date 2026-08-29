// ── Core domain types ──────────────────────────────────────────────────────

export type ExperimentStatus =
  | "draft"
  | "running"
  | "completed"
  | "failed"
  | "archived"
  | "paused";

export type ValidationStatus =
  | "pending"
  | "in_review"
  | "passed"
  | "failed"
  | "conditionally_passed";

export type EvidenceType =
  | "quantitative"
  | "qualitative"
  | "statistical"
  | "computational"
  | "observational";

export type KnowledgeStatus = "hypothesis" | "theory" | "established" | "refuted";

export type DatasetStatus = "active" | "archived" | "processing" | "degraded";

export type ReportStatus = "draft" | "published" | "archived";

// ── Researcher ──────────────────────────────────────────────────────────────

export interface Researcher {
  id: string;
  name: string;
  avatar?: string;
  role: string;
  email: string;
}

// ── Experiment ──────────────────────────────────────────────────────────────

export interface Experiment {
  id: string; // EXP-2026-001
  hypothesisId: string; // HYP-2026-014
  title: string;
  description: string;
  status: ExperimentStatus;
  researcher: Researcher;
  tags: string[];
  metrics: ExperimentMetrics;
  createdAt: string;
  updatedAt: string;
  startedAt?: string;
  completedAt?: string;
  strategy: string;
  universe: string;
  timeframe: string;
}

export interface ExperimentMetrics {
  sharpe?: number;
  returns?: number;
  maxDrawdown?: number;
  winRate?: number;
  trades?: number;
  alpha?: number;
  beta?: number;
}

// ── Evidence ────────────────────────────────────────────────────────────────

export interface Evidence {
  id: string; // EVID-2026-091
  experimentId: string;
  title: string;
  type: EvidenceType;
  summary: string;
  confidence: number; // 0–1
  tags: string[];
  researcher: Researcher;
  createdAt: string;
  updatedAt: string;
  linkedHypotheses: string[];
}

// ── Knowledge ───────────────────────────────────────────────────────────────

export interface Knowledge {
  id: string; // KNW-2026-007
  title: string;
  summary: string;
  status: KnowledgeStatus;
  confidence: number;
  supportingEvidence: string[];
  contradictingEvidence: string[];
  tags: string[];
  researcher: Researcher;
  createdAt: string;
  updatedAt: string;
  citations: number;
}

// ── Validation ──────────────────────────────────────────────────────────────

export interface Validation {
  id: string; // VAL-2026-033
  experimentId: string;
  title: string;
  status: ValidationStatus;
  reviewer: Researcher;
  score?: number;
  findings: string[];
  recommendations: string[];
  createdAt: string;
  updatedAt: string;
  completedAt?: string;
}

// ── Dataset ─────────────────────────────────────────────────────────────────

export interface Dataset {
  id: string; // DS-2026-012
  name: string;
  description: string;
  status: DatasetStatus;
  source: string;
  format: string;
  rows: number;
  columns: number;
  startDate: string;
  endDate: string;
  symbols: string[];
  tags: string[];
  updatedAt: string;
  sizeBytes: number;
}

// ── Report ──────────────────────────────────────────────────────────────────

export interface Report {
  id: string; // RPT-2026-005
  title: string;
  status: ReportStatus;
  author: Researcher;
  summary: string;
  tags: string[];
  experiments: string[];
  createdAt: string;
  updatedAt: string;
  publishedAt?: string;
  views: number;
}

// ── Activity ─────────────────────────────────────────────────────────────────

export type ActivityType =
  | "experiment_created"
  | "experiment_completed"
  | "evidence_added"
  | "validation_started"
  | "validation_completed"
  | "knowledge_created"
  | "report_published"
  | "dataset_updated";

export interface ActivityItem {
  id: string;
  type: ActivityType;
  title: string;
  description: string;
  researcher: Researcher;
  timestamp: string;
  entityId: string;
  entityType: string;
}

// ── Dashboard ────────────────────────────────────────────────────────────────

export interface DashboardStats {
  activeExperiments: number;
  pendingValidations: number;
  totalEvidence: number;
  knowledgeEntries: number;
  experimentsThisWeek: number;
  successRate: number;
}

export interface ResearchProgress {
  month: string;
  experiments: number;
  evidence: number;
  validations: number;
}

// ── API ──────────────────────────────────────────────────────────────────────

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  pageSize: number;
  hasMore: boolean;
}

export interface ApiError {
  code: string;
  message: string;
  details?: Record<string, unknown>;
}

// ── UI State ─────────────────────────────────────────────────────────────────

export type Theme = "dark" | "light" | "system";

export type NavItem = {
  id: string;
  label: string;
  href: string;
  icon: string;
  badge?: number;
  description?: string;
};

export type NotificationSeverity = "info" | "success" | "warning" | "error";

export interface Notification {
  id: string;
  title: string;
  message: string;
  severity: NotificationSeverity;
  timestamp: string;
  read: boolean;
  entityId?: string;
  entityType?: string;
}

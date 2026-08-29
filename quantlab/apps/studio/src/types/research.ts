// ── Research Journey Types ────────────────────────────────────────────────────

// ── Hypothesis ───────────────────────────────────────────────────────────────

export type HypothesisStatus = "draft" | "active" | "testing" | "validated" | "rejected" | "archived";

export interface HypothesisObjective {
  id: string;
  text: string;
}

export interface HypothesisAssumption {
  id: string;
  text: string;
}

export interface SuccessCriterion {
  id: string;
  metric: string;
  threshold: string;
  direction: "above" | "below" | "between";
}

export interface ThreatToValidity {
  id: string;
  category: "internal" | "external" | "statistical" | "construct";
  description: string;
  mitigation: string;
}

export interface Hypothesis {
  id: string;
  title: string;
  statement: string;
  rationale: string;
  status: HypothesisStatus;
  tags: string[];
  objectives: HypothesisObjective[];
  assumptions: HypothesisAssumption[];
  successCriteria: SuccessCriterion[];
  threatsToValidity: ThreatToValidity[];
  researcherId: string;
  createdAt: string;
  updatedAt: string;
  linkedExperiments: string[];
}

// ── Experiment Builder ────────────────────────────────────────────────────────

export type ValidationProfile = "standard" | "rigorous" | "exploratory" | "production";
export type ExecutionPriority = "low" | "normal" | "high";

export interface FeatureConfig {
  id: string;
  name: string;
  category: string;
  description: string;
  parameters: Record<string, number | string | boolean>;
  enabled: boolean;
}

export interface ExperimentParameter {
  id: string;
  name: string;
  value: number | string | boolean;
  type: "number" | "string" | "boolean" | "range";
  min?: number;
  max?: number;
  description: string;
}

export interface ExperimentConfig {
  id: string;
  hypothesisId: string;
  title: string;
  description: string;
  datasetIds: string[];
  features: FeatureConfig[];
  parameters: ExperimentParameter[];
  validationProfile: ValidationProfile;
  priority: ExecutionPriority;
  startDate: string;
  endDate: string;
  lookbackDays: number;
  walkthroughPeriods: number;
}

export interface ExecutionEstimate {
  durationMinutes: number;
  resourceUnits: number;
  confidence: "low" | "medium" | "high";
  warnings: string[];
}

// ── Dataset Qualification ─────────────────────────────────────────────────────

export type QualificationStatus = "qualified" | "qualified_with_warnings" | "disqualified";
export type CheckSeverity = "pass" | "warning" | "failure";

export interface QualificationCheck {
  id: string;
  name: string;
  category: "completeness" | "quality" | "coverage" | "consistency" | "timeliness";
  status: CheckSeverity;
  score: number; // 0-100
  message: string;
  details?: string;
}

export interface DatasetQualification {
  id: string;
  datasetId: string;
  experimentConfigId: string;
  overallScore: number; // 0-100
  status: QualificationStatus;
  checks: QualificationCheck[];
  warnings: string[];
  failures: string[];
  recommendations: string[];
  qualifiedAt: string;
  reviewedBy?: string;
  approved?: boolean;
  approvedAt?: string;
  rejectionReason?: string;
}

// ── Experiment Execution ──────────────────────────────────────────────────────

export type ExperimentLifecycleStatus =
  | "queued"
  | "initializing"
  | "running"
  | "evidence_created"
  | "validating"
  | "completed"
  | "failed";

export interface LifecycleEvent {
  id: string;
  status: ExperimentLifecycleStatus;
  label: string;
  description: string;
  timestamp: string | null;
  durationMs?: number;
  isActive: boolean;
  isCompleted: boolean;
}

export interface LogEntry {
  id: string;
  timestamp: string;
  level: "info" | "warn" | "error" | "debug" | "success";
  message: string;
  source: string;
}

export interface ExperimentExecution {
  id: string;
  experimentConfigId: string;
  status: ExperimentLifecycleStatus;
  progress: number; // 0-100
  lifecycle: LifecycleEvent[];
  logs: LogEntry[];
  startedAt: string | null;
  completedAt: string | null;
  evidenceIds: string[];
  validationIds: string[];
}

// ── Evidence Review ───────────────────────────────────────────────────────────

export interface EvidenceChecksum {
  algorithm: "sha256" | "sha512" | "md5";
  value: string;
}

export interface EvidenceVersion {
  version: number;
  createdAt: string;
  createdBy: string;
  changeNote: string;
  checksum: EvidenceChecksum;
}

export interface EvidenceRelationship {
  id: string;
  type: "supports" | "contradicts" | "extends" | "supersedes" | "references";
  targetId: string;
  targetTitle: string;
  targetType: "evidence" | "hypothesis" | "experiment";
  strength: number; // 0-1
  note?: string;
}

export interface EvidenceReview {
  id: string;
  evidenceId: string;
  checksum: EvidenceChecksum;
  versions: EvidenceVersion[];
  relationships: EvidenceRelationship[];
  confidenceScore: number; // 0-1
  confidenceFactors: { label: string; weight: number; score: number }[];
  reviewStatus: "pending" | "reviewed" | "approved" | "flagged";
  reviewNotes?: string;
}

// ── Validation Review ─────────────────────────────────────────────────────────

export interface ValidationWarning {
  id: string;
  severity: "low" | "medium" | "high" | "critical";
  category: string;
  message: string;
  recommendation: string;
}

export interface ValidationReview {
  id: string;
  validationId: string;
  experimentId: string;
  overallStatus: "approved" | "rejected" | "needs_revision" | "pending";
  confidenceScore: number; // 0-1
  warnings: ValidationWarning[];
  recommendations: string[];
  reviewedAt: string | null;
  reviewedBy: string | null;
  notes: string;
}

// ── Research Report ───────────────────────────────────────────────────────────

export interface ReportSection {
  id: string;
  title: string;
  content: string;
  order: number;
}

export interface ReportMetric {
  label: string;
  value: string | number;
  unit?: string;
  trend?: "up" | "down" | "neutral";
  highlight?: boolean;
}

export interface ResearchReport {
  id: string;
  title: string;
  hypothesis: string;
  experimentId: string;
  status: "draft" | "review" | "published";
  executiveSummary: string;
  sections: ReportSection[];
  metrics: ReportMetric[];
  evidenceIds: string[];
  validationIds: string[];
  conclusions: string;
  limitations: string;
  nextSteps: string;
  authorId: string;
  createdAt: string;
  updatedAt: string;
  publishedAt?: string;
  markdownContent: string;
}

// ── Research Journey State ────────────────────────────────────────────────────

export type JourneyStep =
  | "hypothesis"
  | "experiment"
  | "qualification"
  | "execution"
  | "evidence"
  | "validation"
  | "report";

export interface JourneyStepConfig {
  id: JourneyStep;
  label: string;
  description: string;
  icon: string;
  order: number;
}

export interface ResearchJourneyState {
  currentStep: JourneyStep;
  completedSteps: JourneyStep[];
  hypothesis: Partial<Hypothesis> | null;
  experimentConfig: Partial<ExperimentConfig> | null;
  qualification: DatasetQualification | null;
  execution: ExperimentExecution | null;
  evidenceReviews: EvidenceReview[];
  validationReview: ValidationReview | null;
  report: Partial<ResearchReport> | null;
}

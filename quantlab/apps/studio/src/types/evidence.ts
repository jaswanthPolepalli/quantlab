// ── Evidence Explorer – Extended Types ──────────────────────────────────────

import type { EvidenceType, ValidationStatus, Researcher } from "./index";

// Re-export for convenience
export type { EvidenceType, ValidationStatus };

// ── Relationship ─────────────────────────────────────────────────────────────

export type RelationshipKind =
  | "supports"
  | "contradicts"
  | "extends"
  | "duplicates"
  | "derived_from";

export interface EvidenceRelationship {
  id: string;
  sourceId: string;
  targetId: string;
  kind: RelationshipKind;
  description: string;
  strength: number; // 0–1
  createdAt: string;
  createdBy: Researcher;
}

// ── Version ──────────────────────────────────────────────────────────────────

export interface EvidenceVersion {
  version: number;
  createdAt: string;
  author: Researcher;
  changeType: "created" | "updated" | "validated" | "retracted" | "extended";
  changeSummary: string;
  confidenceDelta?: number; // ± from previous version
  checksum: string;
}

// ── Validation Result ─────────────────────────────────────────────────────────

export interface EvidenceValidation {
  id: string;
  validatorId: string; // VAL-XXXX
  status: ValidationStatus;
  score?: number;
  reviewer: Researcher;
  completedAt?: string;
  findings: string[];
  recommendations: string[];
}

// ── Confidence History ────────────────────────────────────────────────────────

export interface ConfidencePoint {
  date: string;
  confidence: number;
  event?: string; // label for significant event
}

// ── Rich Evidence Record ──────────────────────────────────────────────────────

export interface RichEvidence {
  id: string;
  experimentId: string;
  hypothesisId: string;
  datasetId: string;
  researchProgram: string;
  title: string;
  type: EvidenceType;
  summary: string;
  methodology: string;
  findings: string;
  limitations: string;
  confidence: number; // 0–1
  confidenceHistory: ConfidencePoint[];
  validationStatus: ValidationStatus;
  validation?: EvidenceValidation;
  tags: string[];
  researcher: Researcher;
  reviewers: Researcher[];
  checksum: string;
  version: number;
  versions: EvidenceVersion[];
  relatedIds: string[]; // IDs of related evidence
  createdAt: string;
  updatedAt: string;
  publishedAt?: string;
  metrics: EvidenceMetrics;
  datasetInfo: DatasetSummary;
  experimentInfo: ExperimentSummary;
}

// ── Supporting Types ──────────────────────────────────────────────────────────

export interface EvidenceMetrics {
  sharpe?: number;
  returns?: number;
  maxDrawdown?: number;
  winRate?: number;
  alpha?: number;
  beta?: number;
  informationRatio?: number;
  calmarRatio?: number;
  sortinoRatio?: number;
  pValue?: number;
  tStatistic?: number;
  sampleSize?: number;
}

export interface DatasetSummary {
  id: string;
  name: string;
  source: string;
  startDate: string;
  endDate: string;
  rowCount: number;
}

export interface ExperimentSummary {
  id: string;
  title: string;
  strategy: string;
  universe: string;
  status: string;
}

// ── Filter / Search ──────────────────────────────────────────────────────────

export interface EvidenceFilters {
  search: string;
  types: EvidenceType[];
  validationStatuses: ValidationStatus[];
  researchPrograms: string[];
  datasets: string[];
  researchers: string[];
  tags: string[];
  confidenceMin: number;
  confidenceMax: number;
  dateFrom: string;
  dateTo: string;
}

export const DEFAULT_FILTERS: EvidenceFilters = {
  search: "",
  types: [],
  validationStatuses: [],
  researchPrograms: [],
  datasets: [],
  researchers: [],
  tags: [],
  confidenceMin: 0,
  confidenceMax: 1,
  dateFrom: "",
  dateTo: "",
};

export type EvidenceSortField =
  | "createdAt"
  | "updatedAt"
  | "confidence"
  | "title"
  | "type"
  | "validationStatus";

export interface EvidenceSort {
  field: EvidenceSortField;
  direction: "asc" | "desc";
}

export type EvidenceViewMode = "grid" | "list";

// ── Saved View ────────────────────────────────────────────────────────────────

export interface SavedView {
  id: string;
  name: string;
  filters: EvidenceFilters;
  sort: EvidenceSort;
  viewMode: EvidenceViewMode;
  createdAt: string;
  isDefault?: boolean;
}

// ── Comparison ────────────────────────────────────────────────────────────────

export interface EvidenceDiff {
  field: string;
  label: string;
  left: unknown;
  right: unknown;
  changed: boolean;
  changeType?: "added" | "removed" | "modified";
}

// ── Timeline Event ────────────────────────────────────────────────────────────

export interface TimelineEvent {
  id: string;
  evidenceId: string;
  evidenceTitle: string;
  type: "created" | "updated" | "validated" | "related" | "retracted";
  experimentId: string;
  hypothesisId: string;
  datasetId: string;
  researchProgram: string;
  researcher: Researcher;
  timestamp: string;
  description: string;
  confidence?: number;
}

// ── Graph Node / Edge ─────────────────────────────────────────────────────────

export interface GraphNode {
  id: string;
  label: string;
  type: EvidenceType;
  confidence: number;
  validationStatus: ValidationStatus;
  x?: number;
  y?: number;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  kind: RelationshipKind;
  strength: number;
}

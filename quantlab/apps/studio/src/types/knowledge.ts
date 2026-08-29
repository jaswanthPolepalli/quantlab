// ── Knowledge Explorer Domain Types ─────────────────────────────────────────

export type KnowledgeStatus = "hypothesis" | "theory" | "established" | "refuted";

export type EdgeType =
  | "supports"
  | "contradicts"
  | "extends"
  | "duplicates"
  | "derived_from";

export type NodeType =
  | "knowledge"
  | "evidence"
  | "experiment"
  | "hypothesis"
  | "dataset"
  | "research_program";

export type RecommendationType =
  | "repeat_bearish_regime"
  | "increase_sample_size"
  | "add_volatility_filter"
  | "rerun_updated_dataset"
  | "validate_additional_markets"
  | "reduce_universe"
  | "add_transaction_costs"
  | "extend_time_horizon"
  | "add_regime_conditioning"
  | "peer_review";

// ── Research Program ─────────────────────────────────────────────────────────

export interface ResearchProgram {
  id: string; // RP-001
  name: string;
  description: string;
  lead: string; // researcher id
  status: "active" | "completed" | "paused" | "planning";
  knowledgeIds: string[];
  hypothesisIds: string[];
  experimentIds: string[];
  evidenceIds: string[];
  datasetIds: string[];
  startDate: string;
  endDate?: string;
  tags: string[];
  color: string; // for graph/badge coloring
}

// ── Hypothesis ───────────────────────────────────────────────────────────────

export interface KnowledgeHypothesis {
  id: string; // HYP-2026-001
  title: string;
  description: string;
  status: "open" | "supported" | "refuted" | "inconclusive";
  confidence: number; // 0-1
  researchProgramId: string;
  experimentIds: string[];
  evidenceIds: string[];
  knowledgeIds: string[];
  tags: string[];
  researcherId: string;
  createdAt: string;
  updatedAt: string;
}

// ── Extended Knowledge ───────────────────────────────────────────────────────

export interface KnowledgeEntity {
  id: string; // KNW-2026-001
  title: string;
  summary: string;
  status: KnowledgeStatus;
  confidence: number; // 0-1
  researchProgramId: string;
  supportingHypotheses: string[];
  contradictingHypotheses: string[];
  supportingEvidence: string[];
  contradictingEvidence: string[];
  relatedExperiments: string[];
  relatedDatasets: string[];
  tags: string[];
  researcherId: string;
  createdAt: string;
  updatedAt: string;
  citations: number;
  validationHistory: ValidationEvent[];
  confidenceHistory: ConfidencePoint[];
  recommendations: KnowledgeRecommendation[];
}

export interface ValidationEvent {
  id: string;
  date: string;
  type: "peer_review" | "replication" | "out_of_sample" | "live_test";
  outcome: "passed" | "failed" | "conditional";
  notes: string;
  researcherId: string;
  confidenceDelta: number;
}

export interface ConfidencePoint {
  date: string;
  confidence: number;
  event?: string | undefined; // label for milestone
}

export interface KnowledgeRecommendation {
  id: string;
  type: RecommendationType;
  title: string;
  rationale: string;
  priority: "high" | "medium" | "low";
  estimatedEffort: "low" | "medium" | "high";
  expectedImpact: string;
}

// ── Knowledge Graph ──────────────────────────────────────────────────────────

export interface GraphNode {
  id: string;
  type: NodeType;
  label: string;
  confidence?: number | undefined;
  status?: string | undefined;
  researchProgramId?: string | undefined;
  x?: number | undefined;
  y?: number | undefined;
  radius?: number | undefined;
  color?: string | undefined;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  type: EdgeType;
  weight?: number;
}

export interface KnowledgeGraph {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

// ── Contradiction ────────────────────────────────────────────────────────────

export interface Contradiction {
  id: string;
  title: string;
  type: "evidence" | "hypothesis" | "validation";
  entityAId: string;
  entityATitle: string;
  entityBId: string;
  entityBTitle: string;
  description: string;
  severity: "minor" | "moderate" | "major";
  resolutionSuggestions: string[];
  researchProgramIds: string[];
  status: "open" | "investigating" | "resolved";
  createdAt: string;
}

// ── Search / Filter ──────────────────────────────────────────────────────────

export interface KnowledgeFilters {
  query: string;
  status: KnowledgeStatus | "all";
  researchProgramId: string | "all";
  confidenceMin: number;
  confidenceMax: number;
  tags: string[];
  researcherId: string | "all";
  dateFrom: string;
  dateTo: string;
  sortBy: "confidence" | "updatedAt" | "citations" | "title";
  sortOrder: "asc" | "desc";
  view: "grid" | "table";
}

export interface SavedView {
  id: string;
  name: string;
  filters: Partial<KnowledgeFilters>;
  createdAt: string;
}

// ── API Response shapes ──────────────────────────────────────────────────────

export interface KnowledgeListResponse {
  data: KnowledgeEntity[];
  total: number;
  page: number;
  pageSize: number;
  hasMore: boolean;
}

export interface KnowledgeDetailResponse {
  knowledge: KnowledgeEntity;
  relatedKnowledge: KnowledgeEntity[];
  contradictions: Contradiction[];
}

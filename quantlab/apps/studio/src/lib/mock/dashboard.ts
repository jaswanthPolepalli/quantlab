import type { DashboardStats, ResearchProgress } from "@/types";

export const MOCK_DASHBOARD_STATS: DashboardStats = {
  activeExperiments: 3,
  pendingValidations: 3,
  totalEvidence: 8,
  knowledgeEntries: 7,
  experimentsThisWeek: 2,
  successRate: 0.71,
};

export const MOCK_RESEARCH_PROGRESS: ResearchProgress[] = [
  { month: "Aug 2025", experiments: 2, evidence: 3, validations: 1 },
  { month: "Sep 2025", experiments: 3, evidence: 5, validations: 2 },
  { month: "Oct 2025", experiments: 4, evidence: 7, validations: 3 },
  { month: "Nov 2025", experiments: 5, evidence: 9, validations: 4 },
  { month: "Dec 2025", experiments: 4, evidence: 6, validations: 3 },
  { month: "Jan 2026", experiments: 6, evidence: 8, validations: 5 },
];

export const MOCK_VALIDATION_STATUS = {
  passed: 3,
  conditionally_passed: 1,
  in_review: 2,
  pending: 1,
  failed: 0,
};

export const MOCK_EVIDENCE_SUMMARY = {
  statistical: 3,
  quantitative: 2,
  computational: 2,
  observational: 1,
  qualitative: 0,
};

export const MOCK_KNOWLEDGE_GROWTH = [
  { month: "Aug 2025", established: 2, theory: 1, hypothesis: 2 },
  { month: "Sep 2025", established: 3, theory: 2, hypothesis: 3 },
  { month: "Oct 2025", established: 4, theory: 2, hypothesis: 4 },
  { month: "Nov 2025", established: 4, theory: 3, hypothesis: 3 },
  { month: "Dec 2025", established: 5, theory: 3, hypothesis: 4 },
  { month: "Jan 2026", established: 6, theory: 2, hypothesis: 5 },
];

/**
 * Research Journey Mock Services
 * Extends the core mock API layer with journey-specific operations.
 */

import type {
  Hypothesis,
  ExperimentConfig,
  DatasetQualification,
  ExperimentExecution,
  EvidenceReview,
  ValidationReview,
  ResearchReport,
  ExperimentLifecycleStatus,
  LogEntry,
  LifecycleEvent,
} from "@/types/research";

import {
  MOCK_HYPOTHESES,
  MOCK_EXPERIMENT_CONFIGS,
  MOCK_QUALIFICATIONS,
  MOCK_EXECUTIONS,
  MOCK_EVIDENCE_REVIEWS,
  MOCK_VALIDATION_REVIEWS,
  MOCK_RESEARCH_REPORTS,
  MOCK_FEATURES,
  MOCK_PARAMETERS,
} from "./research";

const delay = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));
const rnd = (min = 120, max = 480) =>
  delay(Math.floor(Math.random() * (max - min) + min));

// ── Hypothesis Service ────────────────────────────────────────────────────────

export const hypothesisService = {
  async list(): Promise<Hypothesis[]> {
    await rnd();
    return [...MOCK_HYPOTHESES];
  },

  async getById(id: string): Promise<Hypothesis | null> {
    await rnd(60, 180);
    return MOCK_HYPOTHESES.find((h) => h.id === id) ?? null;
  },

  async create(data: Partial<Hypothesis>): Promise<Hypothesis> {
    await rnd(200, 500);
    const now = new Date().toISOString();
    const id = `HYP-2026-${String(MOCK_HYPOTHESES.length + 1).padStart(3, "0")}`;
    const hypothesis: Hypothesis = {
      id,
      title: data.title ?? "Untitled Hypothesis",
      statement: data.statement ?? "",
      rationale: data.rationale ?? "",
      status: "draft",
      tags: data.tags ?? [],
      objectives: data.objectives ?? [],
      assumptions: data.assumptions ?? [],
      successCriteria: data.successCriteria ?? [],
      threatsToValidity: data.threatsToValidity ?? [],
      researcherId: data.researcherId ?? "res-001",
      createdAt: now,
      updatedAt: now,
      linkedExperiments: [],
    };
    MOCK_HYPOTHESES.push(hypothesis);
    return hypothesis;
  },

  async update(id: string, data: Partial<Hypothesis>): Promise<Hypothesis | null> {
    await rnd(150, 350);
    const idx = MOCK_HYPOTHESES.findIndex((h) => h.id === id);
    if (idx === -1) return null;
    const updated = {
      ...MOCK_HYPOTHESES[idx]!,
      ...data,
      updatedAt: new Date().toISOString(),
    };
    MOCK_HYPOTHESES[idx] = updated;
    return updated;
  },

  async saveDraft(id: string, data: Partial<Hypothesis>): Promise<Hypothesis | null> {
    return hypothesisService.update(id, { ...data, status: "draft" });
  },
};

// ── Experiment Config Service ─────────────────────────────────────────────────

export const experimentConfigService = {
  async getForHypothesis(hypothesisId: string): Promise<ExperimentConfig | null> {
    await rnd(80, 200);
    return MOCK_EXPERIMENT_CONFIGS.find((c) => c.hypothesisId === hypothesisId) ?? null;
  },

  async getById(id: string): Promise<ExperimentConfig | null> {
    await rnd(80, 200);
    return MOCK_EXPERIMENT_CONFIGS.find((c) => c.id === id) ?? null;
  },

  async getAvailableFeatures() {
    await rnd(60, 150);
    return [...MOCK_FEATURES];
  },

  async getDefaultParameters() {
    await rnd(60, 150);
    return [...MOCK_PARAMETERS];
  },

  async create(data: Partial<ExperimentConfig>): Promise<ExperimentConfig> {
    await rnd(200, 500);
    const now = new Date().toISOString();
    const id = `cfg-${String(MOCK_EXPERIMENT_CONFIGS.length + 1).padStart(3, "0")}`;
    const config: ExperimentConfig = {
      id,
      hypothesisId: data.hypothesisId ?? "",
      title: data.title ?? "Untitled Configuration",
      description: data.description ?? "",
      datasetIds: data.datasetIds ?? [],
      features: data.features ?? [],
      parameters: data.parameters ?? [],
      validationProfile: data.validationProfile ?? "standard",
      priority: data.priority ?? "normal",
      startDate: data.startDate ?? "2020-01-01",
      endDate: data.endDate ?? "2025-12-31",
      lookbackDays: data.lookbackDays ?? 252,
      walkthroughPeriods: data.walkthroughPeriods ?? 4,
    };
    MOCK_EXPERIMENT_CONFIGS.push(config);
    return config;
  },

  async update(id: string, data: Partial<ExperimentConfig>): Promise<ExperimentConfig | null> {
    await rnd(150, 300);
    const idx = MOCK_EXPERIMENT_CONFIGS.findIndex((c) => c.id === id);
    if (idx === -1) return null;
    const updated = { ...MOCK_EXPERIMENT_CONFIGS[idx]!, ...data };
    MOCK_EXPERIMENT_CONFIGS[idx] = updated;
    return updated;
  },

  async getExecutionEstimate(configId: string) {
    await rnd(200, 600);
    const config = MOCK_EXPERIMENT_CONFIGS.find((c) => c.id === configId);
    const base = config ? config.walkthroughPeriods * 4 : 16;
    return {
      durationMinutes: base + Math.floor(Math.random() * 8),
      resourceUnits: Math.floor(base * 1.5),
      confidence: "high" as const,
      warnings:
        config?.validationProfile === "rigorous"
          ? ["Rigorous validation profile will extend runtime by ~30%"]
          : [],
    };
  },
};

// ── Dataset Qualification Service ─────────────────────────────────────────────

export const qualificationService = {
  async getForConfig(configId: string): Promise<DatasetQualification | null> {
    await rnd(80, 200);
    return MOCK_QUALIFICATIONS.find((q) => q.experimentConfigId === configId) ?? null;
  },

  async getById(id: string): Promise<DatasetQualification | null> {
    await rnd(80, 200);
    return MOCK_QUALIFICATIONS.find((q) => q.id === id) ?? null;
  },

  async runQualification(configId: string): Promise<DatasetQualification> {
    // Simulates a slow qualification process
    await delay(1200);
    const existing = MOCK_QUALIFICATIONS.find((q) => q.experimentConfigId === configId);
    if (existing) {
      const updated = { ...existing, qualifiedAt: new Date().toISOString() };
      const idx = MOCK_QUALIFICATIONS.indexOf(existing);
      MOCK_QUALIFICATIONS[idx] = updated;
      return updated;
    }
    return MOCK_QUALIFICATIONS[0]!;
  },

  async approve(id: string, reviewerId: string): Promise<DatasetQualification | null> {
    await rnd(200, 400);
    const idx = MOCK_QUALIFICATIONS.findIndex((q) => q.id === id);
    if (idx === -1) return null;
    const updated = {
      ...MOCK_QUALIFICATIONS[idx]!,
      approved: true,
      approvedAt: new Date().toISOString(),
      reviewedBy: reviewerId,
    };
    MOCK_QUALIFICATIONS[idx] = updated;
    return updated;
  },

  async reject(id: string, reviewerId: string, reason: string): Promise<DatasetQualification | null> {
    await rnd(200, 400);
    const idx = MOCK_QUALIFICATIONS.findIndex((q) => q.id === id);
    if (idx === -1) return null;
    const updated = {
      ...MOCK_QUALIFICATIONS[idx]!,
      approved: false,
      reviewedBy: reviewerId,
      rejectionReason: reason,
    };
    MOCK_QUALIFICATIONS[idx] = updated;
    return updated;
  },
};

// ── Execution Service (with streaming log simulation) ─────────────────────────

type ExecutionCallback = (execution: ExperimentExecution) => void;

const EXECUTION_STAGES: { status: ExperimentLifecycleStatus; durationMs: number; progress: number }[] = [
  { status: "queued", durationMs: 800, progress: 5 },
  { status: "initializing", durationMs: 1500, progress: 15 },
  { status: "running", durationMs: 4000, progress: 85 },
  { status: "evidence_created", durationMs: 800, progress: 92 },
  { status: "validating", durationMs: 1200, progress: 97 },
  { status: "completed", durationMs: 400, progress: 100 },
];

export const executionService = {
  async getById(id: string): Promise<ExperimentExecution | null> {
    await rnd(80, 200);
    return MOCK_EXECUTIONS.find((e) => e.id === id) ?? null;
  },

  async getForConfig(configId: string): Promise<ExperimentExecution | null> {
    await rnd(80, 200);
    return MOCK_EXECUTIONS.find((e) => e.experimentConfigId === configId) ?? null;
  },

  /**
   * Simulates a live experiment execution with progressive status updates.
   * Calls `onUpdate` at each lifecycle transition, and `onLog` for streaming log lines.
   */
  async runLive(
    configId: string,
    onUpdate: ExecutionCallback,
    onLog: (entry: LogEntry) => void
  ): Promise<ExperimentExecution> {
    const execId = `exec-live-${Date.now()}`;
    const logs: LogEntry[] = [];
    const now = () => new Date().toISOString();

    const addLog = (
      level: LogEntry["level"],
      message: string,
      source: string
    ) => {
      const entry: LogEntry = {
        id: `log-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
        timestamp: now(),
        level,
        message,
        source,
      };
      logs.push(entry);
      onLog(entry);
      return entry;
    };

    const buildLifecycle = (
      currentStatus: ExperimentLifecycleStatus,
      completedStatuses: ExperimentLifecycleStatus[]
    ): LifecycleEvent[] => {
      const stages: ExperimentLifecycleStatus[] = [
        "queued", "initializing", "running", "evidence_created", "validating", "completed",
      ];
      return stages.map((s) => ({
        id: `lc-${s}`,
        status: s,
        label: s === "evidence_created"
          ? "Evidence Created"
          : s.charAt(0).toUpperCase() + s.slice(1).replace("_", " "),
        description: "",
        timestamp: completedStatuses.includes(s) || s === currentStatus ? now() : null,
        isActive: s === currentStatus,
        isCompleted: completedStatuses.includes(s),
      }));
    };

    let execution: ExperimentExecution = {
      id: execId,
      experimentConfigId: configId,
      status: "queued",
      progress: 0,
      lifecycle: buildLifecycle("queued", []),
      logs: [],
      startedAt: now(),
      completedAt: null,
      evidenceIds: [],
      validationIds: [],
    };

    const completedStatuses: ExperimentLifecycleStatus[] = [];

    for (const stage of EXECUTION_STAGES) {
      execution = {
        ...execution,
        status: stage.status,
        progress: stage.progress,
        lifecycle: buildLifecycle(stage.status, [...completedStatuses]),
        logs: [...logs],
      };
      onUpdate({ ...execution });

      // Emit contextual log lines per stage
      if (stage.status === "queued") {
        addLog("info", `Experiment submitted to execution queue (config: ${configId})`, "ExperimentRunner");
      } else if (stage.status === "initializing") {
        addLog("info", "Initialising experiment environment", "ExperimentRunner");
        addLog("info", "Loading configured datasets", "DataLoader");
        addLog("info", "Validating feature configurations", "FeatureEngine");
      } else if (stage.status === "running") {
        addLog("success", "Dataset load complete. Starting walk-forward backtest", "DataLoader");
        addLog("info", "Computing features: SMA(20), SMA(50), RealVol(20), VolumeRatio", "FeatureEngine");
        addLog("info", "Walk-forward period 1/4: 2020-01-01 to 2021-06-30", "BacktestEngine");
        await delay(1000);
        addLog("info", "Period 1 complete: Sharpe 1.31, Returns 15.2%, MaxDD -9.1%", "BacktestEngine");
        addLog("info", "Walk-forward period 2/4: 2021-07-01 to 2022-12-31", "BacktestEngine");
        await delay(800);
        addLog("warn", "High volatility regime detected (VIX > 30) — signal degradation expected", "BacktestEngine");
        addLog("info", "Period 2 complete: Sharpe 0.94, Returns 10.8%, MaxDD -12.3%", "BacktestEngine");
        addLog("info", "Walk-forward period 3/4: 2023-01-01 to 2024-06-30", "BacktestEngine");
        await delay(800);
        addLog("info", "Period 3 complete: Sharpe 1.62, Returns 22.1%, MaxDD -6.4%", "BacktestEngine");
        addLog("info", "Walk-forward period 4/4: 2024-07-01 to 2025-12-31", "BacktestEngine");
        await delay(800);
        addLog("info", "Period 4 complete: Sharpe 1.82, Returns 21.9%, MaxDD -7.2%", "BacktestEngine");
        addLog("success", "Walk-forward complete. Aggregated Sharpe: 1.42, Total Returns: 18.7%", "BacktestEngine");
        addLog("info", "Running TCA model. Avg slippage estimate: 38 bps per trade", "TCAModel");
        await delay(400);
        addLog("info", "TCA complete. Net alpha: 4.1% annualised (gross: 7.9%)", "TCAModel");
        addLog("info", "Computing confidence intervals via bootstrap (10,000 iterations)", "StatEngine");
        await delay(400);
        addLog("info", "Bootstrap complete. Sharpe 95% CI: [1.01, 1.84]. p-value: 0.003", "StatEngine");
      } else if (stage.status === "evidence_created") {
        addLog("success", "Evidence serialised: EVID-2026-001 (statistical results)", "EvidenceStore");
        addLog("success", "Evidence serialised: EVID-2026-002 (TCA analysis)", "EvidenceStore");
        execution = { ...execution, evidenceIds: ["EVID-2026-001", "EVID-2026-002"] };
      } else if (stage.status === "validating") {
        addLog("info", "Submitting for peer validation. Reviewer: Sofia Vasquez", "ValidationEngine");
        addLog("info", "Running automated statistical checks", "ValidationEngine");
        execution = { ...execution, validationIds: ["VAL-2026-001"] };
      } else if (stage.status === "completed") {
        addLog("success", "Experiment completed successfully. All artefacts recorded.", "ExperimentRunner");
        execution = { ...execution, completedAt: now(), progress: 100 };
      }

      completedStatuses.push(stage.status);
      execution = {
        ...execution,
        lifecycle: buildLifecycle(stage.status, [...completedStatuses]),
        logs: [...logs],
      };
      onUpdate({ ...execution });

      if (stage.status !== "completed") {
        await delay(stage.durationMs);
      }
    }

    MOCK_EXECUTIONS.push(execution);
    return execution;
  },
};

// ── Evidence Review Service ───────────────────────────────────────────────────

export const evidenceReviewService = {
  async getByEvidenceId(evidenceId: string): Promise<EvidenceReview | null> {
    await rnd(80, 200);
    return MOCK_EVIDENCE_REVIEWS.find((r) => r.evidenceId === evidenceId) ?? null;
  },

  async getForExecution(executionId: string): Promise<EvidenceReview[]> {
    await rnd(100, 250);
    const exec = MOCK_EXECUTIONS.find((e) => e.id === executionId);
    if (!exec) return [];
    return MOCK_EVIDENCE_REVIEWS.filter((r) =>
      exec.evidenceIds.includes(r.evidenceId)
    );
  },

  async list(): Promise<EvidenceReview[]> {
    await rnd(100, 250);
    return [...MOCK_EVIDENCE_REVIEWS];
  },

  async approve(id: string, notes: string): Promise<EvidenceReview | null> {
    await rnd(200, 400);
    const idx = MOCK_EVIDENCE_REVIEWS.findIndex((r) => r.id === id);
    if (idx === -1) return null;
    const updated = {
      ...MOCK_EVIDENCE_REVIEWS[idx]!,
      reviewStatus: "approved" as const,
      reviewNotes: notes,
    };
    MOCK_EVIDENCE_REVIEWS[idx] = updated;
    return updated;
  },
};

// ── Validation Review Service ─────────────────────────────────────────────────

export const validationReviewService = {
  async getForExperiment(experimentId: string): Promise<ValidationReview | null> {
    await rnd(80, 200);
    return MOCK_VALIDATION_REVIEWS.find((r) => r.experimentId === experimentId) ?? null;
  },

  async getById(id: string): Promise<ValidationReview | null> {
    await rnd(80, 200);
    return MOCK_VALIDATION_REVIEWS.find((r) => r.id === id) ?? null;
  },

  async approve(id: string, notes: string): Promise<ValidationReview | null> {
    await rnd(200, 400);
    const idx = MOCK_VALIDATION_REVIEWS.findIndex((r) => r.id === id);
    if (idx === -1) return null;
    const updated = {
      ...MOCK_VALIDATION_REVIEWS[idx]!,
      overallStatus: "approved" as const,
      notes,
      reviewedAt: new Date().toISOString(),
    };
    MOCK_VALIDATION_REVIEWS[idx] = updated;
    return updated;
  },

  async reject(id: string, notes: string): Promise<ValidationReview | null> {
    await rnd(200, 400);
    const idx = MOCK_VALIDATION_REVIEWS.findIndex((r) => r.id === id);
    if (idx === -1) return null;
    const updated = {
      ...MOCK_VALIDATION_REVIEWS[idx]!,
      overallStatus: "rejected" as const,
      notes,
      reviewedAt: new Date().toISOString(),
    };
    MOCK_VALIDATION_REVIEWS[idx] = updated;
    return updated;
  },
};

// ── Research Report Service ───────────────────────────────────────────────────

export const researchReportService = {
  async list(): Promise<ResearchReport[]> {
    await rnd();
    return [...MOCK_RESEARCH_REPORTS];
  },

  async getById(id: string): Promise<ResearchReport | null> {
    await rnd(80, 200);
    return MOCK_RESEARCH_REPORTS.find((r) => r.id === id) ?? null;
  },

  async getForExperiment(experimentId: string): Promise<ResearchReport | null> {
    await rnd(80, 200);
    return MOCK_RESEARCH_REPORTS.find((r) => r.experimentId === experimentId) ?? null;
  },

  async create(data: Partial<ResearchReport>): Promise<ResearchReport> {
    await rnd(300, 600);
    const now = new Date().toISOString();
    const report: ResearchReport = {
      id: `rpt-${String(MOCK_RESEARCH_REPORTS.length + 1).padStart(3, "0")}`,
      title: data.title ?? "Untitled Research Report",
      hypothesis: data.hypothesis ?? "",
      experimentId: data.experimentId ?? "",
      status: "draft",
      executiveSummary: data.executiveSummary ?? "",
      sections: data.sections ?? [],
      metrics: data.metrics ?? [],
      evidenceIds: data.evidenceIds ?? [],
      validationIds: data.validationIds ?? [],
      conclusions: data.conclusions ?? "",
      limitations: data.limitations ?? "",
      nextSteps: data.nextSteps ?? "",
      authorId: data.authorId ?? "res-001",
      createdAt: now,
      updatedAt: now,
      markdownContent: data.markdownContent ?? "",
    };
    MOCK_RESEARCH_REPORTS.push(report);
    return report;
  },

  async publish(id: string): Promise<ResearchReport | null> {
    await rnd(300, 700);
    const idx = MOCK_RESEARCH_REPORTS.findIndex((r) => r.id === id);
    if (idx === -1) return null;
    const updated = {
      ...MOCK_RESEARCH_REPORTS[idx]!,
      status: "published" as const,
      publishedAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };
    MOCK_RESEARCH_REPORTS[idx] = updated;
    return updated;
  },

  async exportMarkdown(id: string): Promise<string> {
    await rnd(200, 400);
    const report = MOCK_RESEARCH_REPORTS.find((r) => r.id === id);
    return report?.markdownContent ?? "";
  },
};

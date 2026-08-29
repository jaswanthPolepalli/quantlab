/**
 * Research Journey Mock Data
 * Covers: Hypotheses, ExperimentConfigs, DatasetQualifications,
 * ExperimentExecutions, EvidenceReviews, ValidationReviews, ResearchReports
 */

import type {
  Hypothesis,
  ExperimentConfig,
  DatasetQualification,
  ExperimentExecution,
  EvidenceReview,
  ValidationReview,
  ResearchReport,
  FeatureConfig,
  ExperimentParameter,
  QualificationCheck,
  LifecycleEvent,
  LogEntry,
  EvidenceRelationship,
  EvidenceVersion,
  ValidationWarning,
  ReportSection,
  ReportMetric,
} from "@/types/research";

// ── Hypotheses ───────────────────────────────────────────────────────────────

export const MOCK_HYPOTHESES: Hypothesis[] = [
  {
    id: "HYP-2026-001",
    title: "SMA Crossover Generates Positive Risk-Adjusted Returns on Mid-Cap Equities",
    statement:
      "A 20/50-day Simple Moving Average crossover strategy applied to Russell 2000 constituents will generate a Sharpe ratio ≥ 1.2 on an out-of-sample basis over a 24-month evaluation period, after accounting for transaction costs and slippage.",
    rationale:
      "Momentum persistence in mid-cap equities is well-documented in the academic literature (Jegadeesh & Titman, 1993). SMA crossovers provide a systematic, transparent mechanism to capture this effect. Prior internal research on large-cap universes yielded Sharpe ratios between 0.8–1.6, suggesting mid-cap may offer higher dispersion and thus larger alpha opportunity.",
    status: "testing",
    tags: ["momentum", "sma", "mid-cap", "equities", "systematic"],
    objectives: [
      { id: "obj-1", text: "Establish statistically significant positive Sharpe ratio in OOS backtest" },
      { id: "obj-2", text: "Quantify transaction cost impact and net alpha after realistic TCA" },
      { id: "obj-3", text: "Characterise signal decay across different volatility regimes" },
      { id: "obj-4", text: "Assess capacity constraints for different AUM levels" },
    ],
    assumptions: [
      { id: "ass-1", text: "Historical price data is free from survivorship bias (using point-in-time index membership)" },
      { id: "ass-2", text: "Transaction costs are modelled using bid-ask spreads + 50% market impact for sub-$1B ADV stocks" },
      { id: "ass-3", text: "No regime changes in market microstructure that would invalidate historical signals" },
      { id: "ass-4", text: "Capital capacity assumed at $50M–$500M per strategy sleeve" },
    ],
    successCriteria: [
      { id: "sc-1", metric: "Sharpe Ratio (OOS)", threshold: "1.2", direction: "above" },
      { id: "sc-2", metric: "Max Drawdown", threshold: "-15%", direction: "above" },
      { id: "sc-3", metric: "Win Rate", threshold: "52%", direction: "above" },
      { id: "sc-4", metric: "Net Alpha (annualised)", threshold: "3%", direction: "above" },
      { id: "sc-5", metric: "Statistical Significance (p-value)", threshold: "0.05", direction: "below" },
    ],
    threatsToValidity: [
      {
        id: "tv-1",
        category: "statistical",
        description: "Multiple testing bias from parameter optimisation over 20/50 window selection",
        mitigation: "Apply Bonferroni correction; fix parameters before OOS evaluation",
      },
      {
        id: "tv-2",
        category: "external",
        description: "Strategy crowding: SMA crossovers are widely known and may be arbitraged",
        mitigation: "Test on less-followed Russell 2000 names; capacity analysis",
      },
      {
        id: "tv-3",
        category: "internal",
        description: "Look-ahead bias in index membership data",
        mitigation: "Use FTSE Russell point-in-time constituent dataset (DS-2026-007)",
      },
      {
        id: "tv-4",
        category: "construct",
        description: "Sharpe ratio alone may mask fat-tailed return distributions",
        mitigation: "Report Sortino ratio, CVaR, and full return distribution metrics",
      },
    ],
    researcherId: "res-001",
    createdAt: "2026-01-05T09:00:00Z",
    updatedAt: "2026-01-28T16:42:00Z",
    linkedExperiments: ["EXP-2026-001"],
  },
  {
    id: "HYP-2026-002",
    title: "Volatility-Conditioned Mean Reversion Outperforms Unconditional Bollinger Bands in FX",
    statement:
      "Filtering mean-reversion entry signals in G10 FX pairs to low-implied-volatility regimes (VIX < 18) will improve risk-adjusted returns by at least 20% compared to unconditional Bollinger Band signals.",
    rationale:
      "Mean reversion in FX is stronger in calm markets where carry trade dynamics dominate. During high-vol regimes, trending behaviour tends to overwhelm reversion signals, leading to false entries and large drawdowns.",
    status: "testing",
    tags: ["mean-reversion", "fx", "volatility", "conditioning", "bollinger"],
    objectives: [
      { id: "obj-1", text: "Compare conditional vs unconditional Bollinger Band performance" },
      { id: "obj-2", text: "Determine optimal VIX threshold for regime classification" },
      { id: "obj-3", text: "Assess impact on trade frequency and capital efficiency" },
    ],
    assumptions: [
      { id: "ass-1", text: "VIX is a reliable proxy for G10 FX volatility regime" },
      { id: "ass-2", text: "Sufficient trade count in low-VIX regime (min 200 trades for statistical power)" },
    ],
    successCriteria: [
      { id: "sc-1", metric: "Sharpe Ratio Improvement", threshold: "20%", direction: "above" },
      { id: "sc-2", metric: "Win Rate (conditioned)", threshold: "60%", direction: "above" },
    ],
    threatsToValidity: [
      {
        id: "tv-1",
        category: "statistical",
        description: "VIX threshold optimisation over training data",
        mitigation: "Cross-validate threshold; use fixed 18 from prior research",
      },
    ],
    researcherId: "res-002",
    createdAt: "2026-01-12T11:00:00Z",
    updatedAt: "2026-02-02T10:20:00Z",
    linkedExperiments: ["EXP-2026-002"],
  },
  {
    id: "HYP-2026-NEW",
    title: "Cross-Asset Momentum Factor Timing via Macro Regime Signals",
    statement:
      "A multi-factor momentum portfolio dynamically weighted by macroeconomic regime classification will achieve a Sharpe ratio ≥ 1.5 with maximum drawdown ≤ 12% over a 5-year evaluation period.",
    rationale:
      "Momentum returns are highly regime-dependent. During expansion regimes, momentum tends to persist; during contractions, reversals are common. Explicitly incorporating regime signals (yield curve, PMI, credit spreads) into factor weights should smooth the return profile and improve risk-adjusted outcomes.",
    status: "draft",
    tags: ["momentum", "macro", "regime", "multi-factor", "cross-asset"],
    objectives: [
      { id: "obj-1", text: "Build macro regime classifier using FRED indicators" },
      { id: "obj-2", text: "Demonstrate statistically significant improvement vs static momentum" },
      { id: "obj-3", text: "Validate across multiple asset classes (equities, bonds, commodities)" },
    ],
    assumptions: [
      { id: "ass-1", text: "FRED macro data is available with sufficient history (2000+)" },
      { id: "ass-2", text: "Transaction costs for monthly rebalancing are modest (<50 bps)" },
    ],
    successCriteria: [
      { id: "sc-1", metric: "Sharpe Ratio", threshold: "1.5", direction: "above" },
      { id: "sc-2", metric: "Max Drawdown", threshold: "-12%", direction: "above" },
      { id: "sc-3", metric: "Information Ratio vs Benchmark", threshold: "0.8", direction: "above" },
    ],
    threatsToValidity: [
      {
        id: "tv-1",
        category: "statistical",
        description: "Regime labels constructed ex-post introduce look-ahead bias",
        mitigation: "Use real-time available macro data only; implement strict point-in-time processing",
      },
      {
        id: "tv-2",
        category: "external",
        description: "Structural breaks in macro-momentum relationship post-2020",
        mitigation: "Include COVID-era stress testing; report sub-period performance",
      },
    ],
    researcherId: "res-001",
    createdAt: "2026-02-01T09:00:00Z",
    updatedAt: "2026-02-03T14:00:00Z",
    linkedExperiments: [],
  },
];

// ── Feature Configs ───────────────────────────────────────────────────────────

export const MOCK_FEATURES: FeatureConfig[] = [
  {
    id: "feat-sma-20",
    name: "SMA (20-day)",
    category: "Moving Average",
    description: "20-day Simple Moving Average of adjusted close price",
    parameters: { window: 20, price_field: "adjusted_close" },
    enabled: true,
  },
  {
    id: "feat-sma-50",
    name: "SMA (50-day)",
    category: "Moving Average",
    description: "50-day Simple Moving Average of adjusted close price",
    parameters: { window: 50, price_field: "adjusted_close" },
    enabled: true,
  },
  {
    id: "feat-rsi",
    name: "RSI (14-day)",
    category: "Momentum",
    description: "14-day Relative Strength Index",
    parameters: { window: 14, overbought: 70, oversold: 30 },
    enabled: false,
  },
  {
    id: "feat-vol-20",
    name: "Realised Volatility (20-day)",
    category: "Volatility",
    description: "20-day rolling annualised realised volatility",
    parameters: { window: 20, annualise: true },
    enabled: true,
  },
  {
    id: "feat-atr",
    name: "ATR (14-day)",
    category: "Volatility",
    description: "14-day Average True Range for position sizing",
    parameters: { window: 14, normalise: true },
    enabled: false,
  },
  {
    id: "feat-volume-ratio",
    name: "Volume Ratio",
    category: "Volume",
    description: "Current volume vs 20-day average volume ratio",
    parameters: { window: 20 },
    enabled: true,
  },
];

// ── Experiment Parameters ─────────────────────────────────────────────────────

export const MOCK_PARAMETERS: ExperimentParameter[] = [
  {
    id: "param-fast",
    name: "Fast MA Window",
    value: 20,
    type: "number",
    min: 5,
    max: 50,
    description: "Lookback period for fast moving average signal",
  },
  {
    id: "param-slow",
    name: "Slow MA Window",
    value: 50,
    type: "number",
    min: 20,
    max: 200,
    description: "Lookback period for slow moving average signal",
  },
  {
    id: "param-position-size",
    name: "Position Size (% NAV)",
    value: 2.5,
    type: "number",
    min: 0.5,
    max: 10,
    description: "Maximum position size as percentage of portfolio NAV",
  },
  {
    id: "param-stop-loss",
    name: "Stop Loss (%)",
    value: 5,
    type: "number",
    min: 1,
    max: 20,
    description: "Hard stop loss as percentage from entry price",
  },
  {
    id: "param-min-adv",
    name: "Min ADV Filter ($M)",
    value: 10,
    type: "number",
    min: 1,
    max: 500,
    description: "Minimum 20-day average daily volume in millions USD",
  },
  {
    id: "param-universe-filter",
    name: "Universe Filter",
    value: "point_in_time",
    type: "string",
    description: "Index membership method: point_in_time or current",
  },
  {
    id: "param-rebalance",
    name: "Rebalance Frequency",
    value: "daily",
    type: "string",
    description: "Portfolio rebalancing frequency",
  },
];

// ── Experiment Configs ────────────────────────────────────────────────────────

export const MOCK_EXPERIMENT_CONFIGS: ExperimentConfig[] = [
  {
    id: "cfg-001",
    hypothesisId: "HYP-2026-001",
    title: "SMA Crossover – Full OOS Backtest Configuration",
    description:
      "Production-grade backtest configuration for the SMA 20/50 crossover strategy on Russell 2000 constituents. Includes point-in-time index membership, realistic TCA model, and rigorous OOS evaluation.",
    datasetIds: ["DS-2026-001", "DS-2026-007"],
    features: MOCK_FEATURES.filter((f) => f.enabled),
    parameters: MOCK_PARAMETERS,
    validationProfile: "rigorous",
    priority: "normal",
    startDate: "2020-01-01",
    endDate: "2025-12-31",
    lookbackDays: 252,
    walkthroughPeriods: 4,
  },
];

// ── Dataset Qualification Checks ──────────────────────────────────────────────

const QUAL_CHECKS: QualificationCheck[] = [
  {
    id: "chk-001",
    name: "Missing Value Rate",
    category: "completeness",
    status: "pass",
    score: 98,
    message: "Missing values: 0.31% across all symbols (threshold: 2%)",
    details: "Gaps are concentrated in de-listed names prior to 2005. All active Russell 2000 names show <0.1% gaps.",
  },
  {
    id: "chk-002",
    name: "Survivorship Bias Test",
    category: "quality",
    status: "pass",
    score: 100,
    message: "Point-in-time constituent data validated against FTSE Russell archives",
    details: "Cross-referenced with DS-2026-007 (Russell 2000 Point-in-Time). 99.98% match rate on monthly rebalance dates.",
  },
  {
    id: "chk-003",
    name: "Adjusted Price Continuity",
    category: "consistency",
    status: "pass",
    score: 96,
    message: "Corporate action adjustments validated: splits, dividends, mergers",
    details: "34 symbols had adjustment discontinuities which were manually reviewed and corrected. No residual issues detected.",
  },
  {
    id: "chk-004",
    name: "Date Coverage",
    category: "coverage",
    status: "pass",
    score: 100,
    message: "Full coverage for experiment period: 2020-01-01 to 2025-12-31",
    details: "2,012 trading days covered. No gaps in market calendar.",
  },
  {
    id: "chk-005",
    name: "Data Freshness",
    category: "timeliness",
    status: "pass",
    score: 99,
    message: "Dataset last updated: 2026-02-01T04:00:00Z (29 hours ago)",
    details: "Within acceptable freshness window for backtesting (7-day threshold).",
  },
  {
    id: "chk-006",
    name: "Volume Data Quality",
    category: "quality",
    status: "warning",
    score: 74,
    message: "17 symbols show volume anomalies (halts, dark pool exclusions)",
    details: "Symbols: SWVL, SPCE, GOEV, and 14 others show volume reporting inconsistencies between 2021-2022. Recommend excluding or applying volume filters.",
  },
  {
    id: "chk-007",
    name: "Minimum Symbol Coverage",
    category: "coverage",
    status: "pass",
    score: 97,
    message: "Average 1,847 symbols available per day (Russell 2000 target: 1,800+)",
    details: "Coverage dips to 1,712 during March 2020 COVID period. All subsequent periods show full coverage.",
  },
  {
    id: "chk-008",
    name: "Bid-Ask Spread Data",
    category: "quality",
    status: "warning",
    score: 68,
    message: "Quoted spread data missing for 23% of symbols pre-2018",
    details: "Daily NBBO spread data unavailable for many small-caps before 2018. TCA model will use estimated spreads from volume-price relationships for this period.",
  },
];

export const MOCK_QUALIFICATIONS: DatasetQualification[] = [
  {
    id: "qual-001",
    datasetId: "DS-2026-001",
    experimentConfigId: "cfg-001",
    overallScore: 89,
    status: "qualified_with_warnings",
    checks: QUAL_CHECKS,
    warnings: [
      "17 symbols have volume anomalies between 2021-2022 — consider applying volume filters",
      "Bid-ask spread data estimated for pre-2018 period using volume-price proxy (increases TCA uncertainty)",
    ],
    failures: [],
    recommendations: [
      "Apply ADV filter ≥ $10M to exclude thinly-traded names with volume anomalies",
      "Increase TCA uncertainty buffer to 60 bps for pre-2018 backtest period",
      "Document estimated spread methodology in research report",
    ],
    qualifiedAt: "2026-01-09T10:30:00Z",
    reviewedBy: undefined,
    approved: undefined,
  },
];

// ── Experiment Execution ──────────────────────────────────────────────────────

const LIFECYCLE_EVENTS: LifecycleEvent[] = [
  {
    id: "lc-queued",
    status: "queued",
    label: "Queued",
    description: "Experiment submitted to execution queue",
    timestamp: "2026-01-10T08:00:00Z",
    isActive: false,
    isCompleted: true,
  },
  {
    id: "lc-init",
    status: "initializing",
    label: "Initialising",
    description: "Loading datasets, configuring features, validating parameters",
    timestamp: "2026-01-10T08:00:45Z",
    durationMs: 12340,
    isActive: false,
    isCompleted: true,
  },
  {
    id: "lc-running",
    status: "running",
    label: "Running",
    description: "Executing backtest across 6-year period with walk-forward validation",
    timestamp: "2026-01-10T08:01:05Z",
    durationMs: 847200,
    isActive: false,
    isCompleted: true,
  },
  {
    id: "lc-evidence",
    status: "evidence_created",
    label: "Evidence Created",
    description: "Backtest results serialised and committed to evidence store",
    timestamp: "2026-01-10T08:15:12Z",
    durationMs: 3400,
    isActive: false,
    isCompleted: true,
  },
  {
    id: "lc-validating",
    status: "validating",
    label: "Validating",
    description: "Running statistical validation checks and peer review submission",
    timestamp: "2026-01-10T08:15:16Z",
    durationMs: 5600,
    isActive: false,
    isCompleted: true,
  },
  {
    id: "lc-completed",
    status: "completed",
    label: "Completed",
    description: "Experiment completed successfully. All evidence recorded.",
    timestamp: "2026-01-10T08:15:22Z",
    isActive: false,
    isCompleted: true,
  },
];

const MOCK_LOGS: LogEntry[] = [
  { id: "log-001", timestamp: "2026-01-10T08:00:00Z", level: "info", message: "Experiment EXP-2026-001 submitted to queue", source: "ExperimentRunner" },
  { id: "log-002", timestamp: "2026-01-10T08:00:45Z", level: "info", message: "Initialising experiment environment", source: "ExperimentRunner" },
  { id: "log-003", timestamp: "2026-01-10T08:00:46Z", level: "info", message: "Loading dataset DS-2026-001 (148.2M rows)", source: "DataLoader" },
  { id: "log-004", timestamp: "2026-01-10T08:00:52Z", level: "info", message: "Loading dataset DS-2026-007 (point-in-time constituents)", source: "DataLoader" },
  { id: "log-005", timestamp: "2026-01-10T08:00:58Z", level: "info", message: "Dataset load complete. 2,012 trading days, avg 1,847 symbols/day", source: "DataLoader" },
  { id: "log-006", timestamp: "2026-01-10T08:01:00Z", level: "info", message: "Computing features: SMA(20), SMA(50), RealVol(20), VolumeRatio", source: "FeatureEngine" },
  { id: "log-007", timestamp: "2026-01-10T08:01:05Z", level: "success", message: "Feature computation complete. 4 features × 1,847 symbols × 2,012 days", source: "FeatureEngine" },
  { id: "log-008", timestamp: "2026-01-10T08:01:06Z", level: "info", message: "Starting walk-forward backtest. Period 1/4: 2020-01-01 to 2021-06-30", source: "BacktestEngine" },
  { id: "log-009", timestamp: "2026-01-10T08:04:22Z", level: "info", message: "Period 1 complete: Sharpe 1.31, Returns 15.2%, MaxDD -9.1%", source: "BacktestEngine" },
  { id: "log-010", timestamp: "2026-01-10T08:04:23Z", level: "info", message: "Starting walk-forward period 2/4: 2021-07-01 to 2022-12-31", source: "BacktestEngine" },
  { id: "log-011", timestamp: "2026-01-10T08:07:44Z", level: "warn", message: "Period 2: High volatility regime detected (VIX > 30) for 47 days — signal degradation expected", source: "BacktestEngine" },
  { id: "log-012", timestamp: "2026-01-10T08:08:01Z", level: "info", message: "Period 2 complete: Sharpe 0.94, Returns 10.8%, MaxDD -12.3%", source: "BacktestEngine" },
  { id: "log-013", timestamp: "2026-01-10T08:08:02Z", level: "info", message: "Starting walk-forward period 3/4: 2023-01-01 to 2024-06-30", source: "BacktestEngine" },
  { id: "log-014", timestamp: "2026-01-10T08:11:18Z", level: "info", message: "Period 3 complete: Sharpe 1.62, Returns 22.1%, MaxDD -6.4%", source: "BacktestEngine" },
  { id: "log-015", timestamp: "2026-01-10T08:11:19Z", level: "info", message: "Starting walk-forward period 4/4: 2024-07-01 to 2025-12-31", source: "BacktestEngine" },
  { id: "log-016", timestamp: "2026-01-10T08:14:55Z", level: "info", message: "Period 4 complete: Sharpe 1.82, Returns 21.9%, MaxDD -7.2%", source: "BacktestEngine" },
  { id: "log-017", timestamp: "2026-01-10T08:14:56Z", level: "success", message: "Walk-forward complete. Aggregated Sharpe: 1.42, Total Returns: 18.7%", source: "BacktestEngine" },
  { id: "log-018", timestamp: "2026-01-10T08:15:00Z", level: "info", message: "Running TCA model. Avg slippage estimate: 38 bps per trade", source: "TCAModel" },
  { id: "log-019", timestamp: "2026-01-10T08:15:08Z", level: "info", message: "TCA complete. Net alpha: 4.1% annualised (gross: 7.9%)", source: "TCAModel" },
  { id: "log-020", timestamp: "2026-01-10T08:15:09Z", level: "info", message: "Computing confidence intervals via bootstrap (10,000 iterations)", source: "StatEngine" },
  { id: "log-021", timestamp: "2026-01-10T08:15:11Z", level: "info", message: "Bootstrap complete. Sharpe 95% CI: [1.01, 1.84]. p-value: 0.003", source: "StatEngine" },
  { id: "log-022", timestamp: "2026-01-10T08:15:12Z", level: "success", message: "Evidence created: EVID-2026-001, EVID-2026-002", source: "EvidenceStore" },
  { id: "log-023", timestamp: "2026-01-10T08:15:16Z", level: "info", message: "Submitting for peer validation. Reviewer: res-002 (Sofia Vasquez)", source: "ValidationEngine" },
  { id: "log-024", timestamp: "2026-01-10T08:15:22Z", level: "success", message: "Experiment EXP-2026-001 completed successfully", source: "ExperimentRunner" },
];

export const MOCK_EXECUTIONS: ExperimentExecution[] = [
  {
    id: "exec-001",
    experimentConfigId: "cfg-001",
    status: "completed",
    progress: 100,
    lifecycle: LIFECYCLE_EVENTS,
    logs: MOCK_LOGS,
    startedAt: "2026-01-10T08:00:00Z",
    completedAt: "2026-01-10T08:15:22Z",
    evidenceIds: ["EVID-2026-001", "EVID-2026-002"],
    validationIds: ["VAL-2026-001"],
  },
];

// ── Evidence Reviews ──────────────────────────────────────────────────────────

const EVIDENCE_VERSIONS_001: EvidenceVersion[] = [
  {
    version: 1,
    createdAt: "2026-01-28T17:00:00Z",
    createdBy: "res-001",
    changeNote: "Initial evidence creation from backtest results",
    checksum: { algorithm: "sha256", value: "a3f9e2b1c4d8f7e6a5b9c3d2e1f4a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4" },
  },
  {
    version: 2,
    createdAt: "2026-01-29T10:15:00Z",
    createdBy: "res-001",
    changeNote: "Added regime-conditional breakdown tables; corrected bootstrap seed",
    checksum: { algorithm: "sha256", value: "b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5" },
  },
];

const EVIDENCE_RELATIONSHIPS_001: EvidenceRelationship[] = [
  {
    id: "rel-001",
    type: "supports",
    targetId: "HYP-2026-001",
    targetTitle: "SMA Crossover Generates Positive Risk-Adjusted Returns",
    targetType: "hypothesis",
    strength: 0.88,
    note: "OOS Sharpe of 1.42 exceeds threshold of 1.2 with p < 0.01",
  },
  {
    id: "rel-002",
    type: "references",
    targetId: "EVID-2026-002",
    targetTitle: "Execution Slippage Reduces Alpha by 38 bps",
    targetType: "evidence",
    strength: 0.72,
    note: "Gross performance pre-TCA; must be read alongside TCA evidence",
  },
  {
    id: "rel-003",
    type: "extends",
    targetId: "EXP-2026-005",
    targetTitle: "Cross-Asset Correlation Regime Detection via HMM",
    targetType: "experiment",
    strength: 0.45,
    note: "Regime-conditional analysis extends HMM regime work",
  },
];

export const MOCK_EVIDENCE_REVIEWS: EvidenceReview[] = [
  {
    id: "er-001",
    evidenceId: "EVID-2026-001",
    checksum: {
      algorithm: "sha256",
      value: "b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5",
    },
    versions: EVIDENCE_VERSIONS_001,
    relationships: EVIDENCE_RELATIONSHIPS_001,
    confidenceScore: 0.88,
    confidenceFactors: [
      { label: "Sample Size", weight: 0.25, score: 0.95 },
      { label: "Statistical Rigour", weight: 0.30, score: 0.90 },
      { label: "Reproducibility", weight: 0.20, score: 0.85 },
      { label: "OOS Validation", weight: 0.25, score: 0.80 },
    ],
    reviewStatus: "approved",
    reviewNotes: "Evidence meets rigorous standards. OOS methodology is sound. TCA model assumptions documented.",
  },
  {
    id: "er-002",
    evidenceId: "EVID-2026-002",
    checksum: {
      algorithm: "sha256",
      value: "c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6",
    },
    versions: [
      {
        version: 1,
        createdAt: "2026-01-29T09:30:00Z",
        createdBy: "res-001",
        changeNote: "Initial TCA evidence creation",
        checksum: { algorithm: "sha256", value: "c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6" },
      },
    ],
    relationships: [
      {
        id: "rel-004",
        type: "supports",
        targetId: "EVID-2026-001",
        targetTitle: "SMA 20/50 Positive Sharpe Confirmed in OOS Period",
        targetType: "evidence",
        strength: 0.90,
        note: "TCA quantification required to interpret gross performance",
      },
    ],
    confidenceScore: 0.95,
    confidenceFactors: [
      { label: "Sample Size", weight: 0.25, score: 0.98 },
      { label: "Model Accuracy", weight: 0.30, score: 0.94 },
      { label: "Data Quality", weight: 0.25, score: 0.96 },
      { label: "Methodology", weight: 0.20, score: 0.92 },
    ],
    reviewStatus: "approved",
    reviewNotes: "TCA methodology peer-reviewed and approved. Slippage estimates conservative and well-documented.",
  },
];

// ── Validation Reviews ────────────────────────────────────────────────────────

const VALIDATION_WARNINGS: ValidationWarning[] = [
  {
    id: "vw-001",
    severity: "medium",
    category: "Statistical",
    message: "Sharpe ratio confidence interval is wide: [1.01, 1.84] at 95% CI",
    recommendation: "Extend evaluation period or increase trade count to tighten confidence interval",
  },
  {
    id: "vw-002",
    severity: "low",
    category: "Methodology",
    message: "Regime-conditional performance not formally reported",
    recommendation: "Add performance breakdown by VIX regime to the evidence record",
  },
  {
    id: "vw-003",
    severity: "low",
    category: "Data Quality",
    message: "Pre-2018 TCA uses estimated spreads due to data availability",
    recommendation: "Document estimation methodology; sensitivity-test results to ±20 bps spread assumption",
  },
];

export const MOCK_VALIDATION_REVIEWS: ValidationReview[] = [
  {
    id: "vr-001",
    validationId: "VAL-2026-001",
    experimentId: "EXP-2026-001",
    overallStatus: "approved",
    confidenceScore: 0.87,
    warnings: VALIDATION_WARNINGS,
    recommendations: [
      "Include regime-conditional performance attribution in the final report",
      "Add capacity analysis for $50M, $150M, and $500M AUM levels",
      "Perform sensitivity analysis on 20/50 parameter choice (test 15/45, 25/60)",
    ],
    reviewedAt: "2026-01-31T16:00:00Z",
    reviewedBy: "res-002",
    notes:
      "Overall validation passed. The experiment demonstrates statistically significant positive performance with sound methodology. Three low/medium severity warnings raised — all addressable before report publication. Recommend proceeding to report generation with the noted additions.",
  },
];

// ── Research Reports ──────────────────────────────────────────────────────────

const REPORT_SECTIONS: ReportSection[] = [
  {
    id: "sec-1",
    title: "Research Background & Motivation",
    order: 1,
    content: `## Research Background & Motivation

Momentum strategies have been among the most extensively studied phenomena in financial economics. The foundational work of Jegadeesh & Titman (1993) demonstrated that stocks exhibiting strong recent performance tend to continue outperforming over subsequent months. Simple Moving Average crossovers represent one of the most transparent and replicable mechanisms to systematically capture this effect.

While large-cap implementations are well-documented, the mid-cap universe (Russell 2000) presents unique characteristics:

- **Higher alpha potential**: Greater return dispersion across constituents
- **Lower analyst coverage**: Signals may persist longer before arbitrage
- **Liquidity constraints**: Meaningful capacity limitations requiring careful TCA modelling
- **Higher volatility**: Signal conditioning may be particularly valuable

This research tests whether a systematic 20/50-day SMA crossover, applied with rigorous risk management and realistic transaction cost modelling, can generate economically and statistically significant alpha in the Russell 2000 universe.`,
  },
  {
    id: "sec-2",
    title: "Methodology",
    order: 2,
    content: `## Methodology

### Strategy Construction

**Signal**: Long entry triggered when 20-day SMA crosses above 50-day SMA; exit when 20-day crosses below 50-day. No short positions.

**Universe**: Russell 2000 constituents using point-in-time membership data (DS-2026-007) to eliminate survivorship bias. Minimum ADV filter of $10M applied.

**Position Sizing**: Equal-weight across all active signals, maximum 2.5% per position, maximum 80% invested.

**Risk Controls**: 5% hard stop loss from entry price; maximum sector concentration 25%.

### Walk-Forward Validation

4 non-overlapping periods covering 2020–2025:
1. **Period 1** (2020–H1 2021): Training validation
2. **Period 2** (H2 2021–2022): High-volatility stress period
3. **Period 3** (2023–H1 2024): Recovery and bull market
4. **Period 4** (H2 2024–2025): Most recent OOS period

### Transaction Cost Modelling

Bid-ask spread estimated from NBBO data where available, volume-price proxy for pre-2018 names. Market impact modelled using Almgren-Chriss framework with 50% participation rate assumption for sub-$500M market cap names.

### Statistical Testing

- Primary test: Sharpe ratio significance via bootstrap (10,000 iterations)
- Multiple testing correction: Benjamini-Hochberg procedure
- Additional metrics: Sortino, Calmar, CVaR(95%), and Information Ratio vs IWM benchmark`,
  },
  {
    id: "sec-3",
    title: "Results & Performance Analysis",
    order: 3,
    content: `## Results & Performance Analysis

### Aggregate OOS Performance

| Metric | Gross | Net (After TCA) | Benchmark (IWM) |
|--------|-------|-----------------|-----------------|
| CAGR | 18.7% | 14.6% | 8.3% |
| Sharpe Ratio | 1.42 | 1.18 | 0.71 |
| Max Drawdown | -8.2% | -9.4% | -24.1% |
| Win Rate | 58.3% | 57.1% | — |
| Trades | 347 | 347 | — |
| Alpha (vs IWM) | — | +6.3% p.a. | — |

### Walk-Forward Period Breakdown

The strategy demonstrated consistent positive performance across all four evaluation periods, with Sharpe ratios ranging from 0.94 (high-volatility Period 2) to 1.82 (Period 4). The degradation in Period 2 is consistent with the known weakness of momentum strategies during sharp market dislocations.

### Regime Analysis

Performance is substantially stronger in low-volatility regimes (VIX < 18): Sharpe 1.74 vs 0.81 in high-volatility regimes. This is consistent with the FX evidence from HYP-2026-002.

### Transaction Cost Impact

Average net slippage of 38 bps per round trip, translating to a 4.1% p.a. drag on gross alpha (7.9% gross → 3.8% net alpha over IWM). Sub-$100M market cap names account for 68% of total TCA cost.`,
  },
  {
    id: "sec-4",
    title: "Statistical Significance",
    order: 4,
    content: `## Statistical Significance

### Bootstrap Analysis

Bootstrap (10,000 iterations) of the net Sharpe ratio produced a 95% confidence interval of **[1.01, 1.84]**, confirming the null hypothesis (Sharpe ≤ 0) is rejected at the 1% significance level (p = 0.003).

### Robustness Checks

1. **Parameter sensitivity**: Tested 15/45, 20/50, 25/60, and 30/70 MA combinations. All four produce positive Sharpe ratios (0.89–1.47). Selected 20/50 a priori, not as the best-performing combination.
2. **Sub-period stability**: All four walk-forward periods produce positive Sharpe ratios.
3. **Universe variations**: Small-cap only (<$500M), mid-cap only ($500M–$2B). Both sub-universes profitable; small-cap higher returns but lower Sharpe due to liquidity costs.
4. **Transaction cost sensitivity**: Results remain positive (Sharpe > 0.9) even with TCA assumptions doubled.`,
  },
];

const REPORT_METRICS: ReportMetric[] = [
  { label: "Sharpe Ratio (Net OOS)", value: 1.18, trend: "up", highlight: true },
  { label: "Net CAGR", value: "14.6%", trend: "up", highlight: true },
  { label: "Max Drawdown", value: "-9.4%", trend: "up", highlight: false },
  { label: "Win Rate", value: "57.1%", trend: "neutral", highlight: false },
  { label: "Total Trades", value: 347, trend: "neutral", highlight: false },
  { label: "Net Alpha vs IWM", value: "+6.3% p.a.", trend: "up", highlight: true },
  { label: "Avg TCA per Trade", value: "38 bps", trend: "neutral", highlight: false },
  { label: "Bootstrap p-value", value: 0.003, trend: "up", highlight: false },
  { label: "95% CI Sharpe", value: "[1.01, 1.84]", trend: "neutral", highlight: false },
  { label: "Information Ratio", value: 0.94, trend: "up", highlight: false },
];

const MARKDOWN_CONTENT = `# SMA Crossover Alpha Research Report
## RP-001 | HYP-2026-001 | EXP-2026-001

**Author:** Dr. Arjun Mehta | **Date:** 2026-01-31 | **Status:** Published

---

## Executive Summary

This report presents findings from a systematic evaluation of a 20/50-day Simple Moving Average crossover strategy applied to Russell 2000 constituents over a 6-year out-of-sample backtest period (2020–2025).

**Key Finding:** The strategy generates a net Sharpe ratio of **1.18** (gross: 1.42) with statistical significance at the 1% level (p = 0.003). Net CAGR of 14.6% represents an excess return of 6.3% per annum over the IWM benchmark after realistic transaction costs of 38 bps per trade.

**Recommendation:** The hypothesis is **VALIDATED**. The strategy is recommended for further capacity analysis and potential inclusion in the systematic equity sleeve, subject to the conditions noted in the Validation Review (VAL-2026-001).

---

## Performance Metrics

| Metric | Value |
|--------|-------|
| Net Sharpe Ratio | **1.18** |
| Net CAGR | **14.6%** |
| Max Drawdown | **-9.4%** |
| Win Rate | **57.1%** |
| Net Alpha vs IWM | **+6.3% p.a.** |
| Bootstrap p-value | **0.003** |

---

## Conclusions

1. The SMA 20/50 crossover generates statistically and economically significant positive risk-adjusted returns in the Russell 2000 universe.
2. Transaction costs are material (~4.1% p.a. gross-to-net drag) but do not eliminate the alpha signal.
3. Performance is regime-dependent: Sharpe 1.74 in low-VIX periods vs 0.81 in high-VIX periods.
4. The strategy is robust to parameter perturbation and sub-period variation.

## Limitations

- Capacity constrained below ~$150M AUM for target Sharpe; above this, slippage materially degrades returns
- Performance in high-volatility regimes (VIX > 30) is weak; a volatility filter is recommended for live deployment
- 24-month OOS period, while adequate, is relatively short for a monthly-rebalance strategy

## Next Steps

1. Conduct formal capacity analysis across $50M, $150M, $500M AUM scenarios
2. Develop volatility-conditioned variant (linking to HYP-2026-002 findings)
3. Submit to Investment Committee for inclusion in systematic equity programme
4. Review annually; re-validate if market structure changes materially
`;

export const MOCK_RESEARCH_REPORTS: ResearchReport[] = [
  {
    id: "rpt-001",
    title: "SMA Crossover Alpha on Mid-Cap Equities — Research Report",
    hypothesis: "HYP-2026-001",
    experimentId: "EXP-2026-001",
    status: "published",
    executiveSummary:
      "A systematic 20/50-day SMA crossover strategy applied to Russell 2000 constituents generates a net Sharpe ratio of 1.18 (p = 0.003) with 14.6% net CAGR over a 6-year OOS backtest. The strategy is economically significant even after realistic TCA of 38 bps per trade. Hypothesis HYP-2026-001 is validated. Recommended for further capacity analysis.",
    sections: REPORT_SECTIONS,
    metrics: REPORT_METRICS,
    evidenceIds: ["EVID-2026-001", "EVID-2026-002"],
    validationIds: ["VAL-2026-001"],
    conclusions:
      "Hypothesis validated with high confidence. The SMA crossover strategy demonstrates robust, statistically significant alpha in the Russell 2000 universe. Proceed to capacity analysis and Investment Committee review.",
    limitations:
      "Capacity constrained below ~$150M AUM. Regime-dependent performance requires volatility conditioning for live deployment. 24-month OOS period is adequate but not extensive.",
    nextSteps:
      "1. Capacity analysis at $50M/$150M/$500M. 2. Volatility-conditioned variant development. 3. Investment Committee submission. 4. Annual re-validation schedule.",
    authorId: "res-001",
    createdAt: "2026-01-31T09:00:00Z",
    updatedAt: "2026-01-31T17:30:00Z",
    publishedAt: "2026-01-31T17:30:00Z",
    markdownContent: MARKDOWN_CONTENT,
  },
];

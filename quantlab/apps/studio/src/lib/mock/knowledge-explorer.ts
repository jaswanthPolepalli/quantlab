/**
 * Knowledge Explorer – Comprehensive Mock Data
 * 80 knowledge entities, 100 hypotheses, 150 experiments (refs),
 * 200 evidence links, 60 datasets (refs), 20 research programs
 * Deterministic, cross-linked, realistic quant-finance domain.
 */

import type {
  KnowledgeEntity,
  KnowledgeHypothesis,
  ResearchProgram,
  KnowledgeGraph,
  GraphNode,
  GraphEdge,
  Contradiction,
  ConfidencePoint,
  ValidationEvent,
  KnowledgeRecommendation,
} from "@/types/knowledge";

// ── Helpers ──────────────────────────────────────────────────────────────────

const rp = (n: number) => `RP-${String(n).padStart(3, "0")}`;
const kw = (n: number) => `KNW-2026-${String(n).padStart(3, "0")}`;
const hy = (n: number) => `HYP-2026-${String(n).padStart(3, "0")}`;
const ev = (n: number) => `EVID-2026-${String(n).padStart(3, "0")}`;
const ex = (n: number) => `EXP-2026-${String(n).padStart(3, "0")}`;
const ds = (n: number) => `DS-2026-${String(n).padStart(3, "0")}`;

function confHistory(base: number, events: Array<{ date: string; delta: number; event?: string | undefined }>): ConfidencePoint[] {
  let current = base;
  const pts: ConfidencePoint[] = [{ date: "2024-01-15", confidence: Math.max(0.1, current - 0.3) }];
  for (const e of events) {
    current = Math.min(1, Math.max(0, current + e.delta));
    const pt: ConfidencePoint = { date: e.date, confidence: +current.toFixed(2) };
    if (e.event !== undefined) pt.event = e.event;
    pts.push(pt);
  }
  return pts;
}

function valHistory(items: Array<{ date: string; type: ValidationEvent["type"]; outcome: ValidationEvent["outcome"]; notes: string; rid: string; delta: number }>): ValidationEvent[] {
  return items.map((v, i) => ({
    id: `VAL-EV-${String(i + 1).padStart(3, "0")}`,
    date: v.date,
    type: v.type,
    outcome: v.outcome,
    notes: v.notes,
    researcherId: v.rid,
    confidenceDelta: v.delta,
  }));
}

function recs(items: Array<{ type: KnowledgeRecommendation["type"]; title: string; rationale: string; priority: KnowledgeRecommendation["priority"]; effort: KnowledgeRecommendation["estimatedEffort"]; impact: string }>): KnowledgeRecommendation[] {
  return items.map((r, i) => ({
    id: `REC-${String(i + 1).padStart(3, "0")}`,
    type: r.type,
    title: r.title,
    rationale: r.rationale,
    priority: r.priority,
    estimatedEffort: r.effort,
    expectedImpact: r.impact,
  }));
}

// ── Research Programs (20) ───────────────────────────────────────────────────

export const MOCK_RESEARCH_PROGRAMS: ResearchProgram[] = [
  {
    id: rp(1), name: "SMA Crossover Momentum", description: "Systematic investigation of moving-average crossover signals across equity universes, regimes, and timeframes.", lead: "res-001",
    status: "active", knowledgeIds: [kw(1), kw(6), kw(11), kw(21)], hypothesisIds: [hy(1), hy(2), hy(3)], experimentIds: [ex(1), ex(21), ex(41)],
    evidenceIds: [ev(1), ev(2), ev(21), ev(41)], datasetIds: [ds(1), ds(7)], startDate: "2025-10-01", tags: ["momentum", "sma", "equities"], color: "#6366f1",
  },
  {
    id: rp(2), name: "Volatility Regime Research", description: "Characterising market volatility regimes and their impact on signal performance across asset classes.", lead: "res-001",
    status: "active", knowledgeIds: [kw(2), kw(12), kw(22), kw(32)], hypothesisIds: [hy(4), hy(5), hy(6)], experimentIds: [ex(2), ex(22), ex(42)],
    evidenceIds: [ev(3), ev(22), ev(42)], datasetIds: [ds(3), ds(4)], startDate: "2025-11-01", tags: ["volatility", "regime", "vix"], color: "#f59e0b",
  },
  {
    id: rp(3), name: "HMM Macro Regime Detection", description: "Hidden Markov Models for macro regime classification and cross-asset allocation conditioning.", lead: "res-005",
    status: "active", knowledgeIds: [kw(3), kw(13), kw(23), kw(33)], hypothesisIds: [hy(7), hy(8), hy(9)], experimentIds: [ex(5), ex(23), ex(43)],
    evidenceIds: [ev(4), ev(23), ev(43)], datasetIds: [ds(4), ds(5)], startDate: "2025-09-01", tags: ["hmm", "macro", "regime", "cross-asset"], color: "#10b981",
  },
  {
    id: rp(4), name: "NLP Financial Text Analysis", description: "Natural language processing applied to SEC filings, earnings calls, and analyst reports for alpha generation.", lead: "res-001",
    status: "completed", knowledgeIds: [kw(4), kw(14), kw(24)], hypothesisIds: [hy(10), hy(11), hy(12)], experimentIds: [ex(6), ex(24), ex(44)],
    evidenceIds: [ev(5), ev(24), ev(44)], datasetIds: [ds(8)], startDate: "2025-06-01", endDate: "2025-12-31", tags: ["nlp", "finbert", "sec", "text"], color: "#8b5cf6",
  },
  {
    id: rp(5), name: "Options Microstructure", description: "Implied volatility surface dynamics, skew signals, and options-derived market timing indicators.", lead: "res-003",
    status: "active", knowledgeIds: [kw(5), kw(15), kw(25), kw(35)], hypothesisIds: [hy(13), hy(14), hy(15)], experimentIds: [ex(3), ex(25), ex(45)],
    evidenceIds: [ev(6), ev(25), ev(45)], datasetIds: [ds(3)], startDate: "2025-12-01", tags: ["options", "iv-skew", "vol-surface"], color: "#ec4899",
  },
  {
    id: rp(6), name: "Statistical Arbitrage – ADRs", description: "Cointegration-based pairs trading on ADR/local-share pairs with stress regime filters.", lead: "res-002",
    status: "active", knowledgeIds: [kw(6), kw(16), kw(26), kw(36)], hypothesisIds: [hy(16), hy(17), hy(18)], experimentIds: [ex(7), ex(26), ex(46)],
    evidenceIds: [ev(8), ev(26), ev(46)], datasetIds: [ds(1), ds(9)], startDate: "2025-11-15", tags: ["stat-arb", "adr", "pairs", "cointegration"], color: "#14b8a6",
  },
  {
    id: rp(7), name: "ML Factor Timing", description: "Machine learning models for timing classical factor exposures based on macro and market microstructure features.", lead: "res-003",
    status: "active", knowledgeIds: [kw(7), kw(17), kw(27), kw(37)], hypothesisIds: [hy(19), hy(20), hy(21)], experimentIds: [ex(8), ex(27), ex(47)],
    evidenceIds: [ev(7), ev(27), ev(47)], datasetIds: [ds(4), ds(10)], startDate: "2025-12-15", tags: ["ml", "xgboost", "factor", "macro"], color: "#f97316",
  },
  {
    id: rp(8), name: "Alternative Data – Satellite", description: "Satellite-derived alternative data signals for retail, industrial, and energy sector alpha.", lead: "res-004",
    status: "planning", knowledgeIds: [kw(8), kw(18), kw(28)], hypothesisIds: [hy(22), hy(23), hy(24)], experimentIds: [ex(4), ex(28), ex(48)],
    evidenceIds: [ev(48)], datasetIds: [ds(6)], startDate: "2026-02-01", tags: ["alt-data", "satellite", "retail", "reit"], color: "#a78bfa",
  },
  {
    id: rp(9), name: "FX Mean Reversion", description: "Bollinger-band and z-score mean reversion in G10 FX pairs with volatility-regime conditioning.", lead: "res-002",
    status: "active", knowledgeIds: [kw(9), kw(19), kw(29), kw(39)], hypothesisIds: [hy(25), hy(26), hy(27)], experimentIds: [ex(2), ex(29), ex(49)],
    evidenceIds: [ev(3), ev(29), ev(49)], datasetIds: [ds(2)], startDate: "2025-12-01", tags: ["fx", "mean-reversion", "g10"], color: "#06b6d4",
  },
  {
    id: rp(10), name: "Cross-Asset Momentum", description: "Time-series and cross-sectional momentum across equities, bonds, commodities, and currencies.", lead: "res-005",
    status: "active", knowledgeIds: [kw(10), kw(20), kw(30), kw(40)], hypothesisIds: [hy(28), hy(29), hy(30)], experimentIds: [ex(30), ex(50)],
    evidenceIds: [ev(30), ev(50)], datasetIds: [ds(1), ds(2), ds(4)], startDate: "2025-10-15", tags: ["momentum", "cross-asset", "time-series"], color: "#22c55e",
  },
  {
    id: rp(11), name: "Low Volatility Anomaly", description: "The low-volatility anomaly in equities: robustness, capacity, and interaction with market regimes.", lead: "res-001",
    status: "active", knowledgeIds: [kw(41), kw(51), kw(61), kw(71)], hypothesisIds: [hy(31), hy(32), hy(33)], experimentIds: [ex(31), ex(51)],
    evidenceIds: [ev(31), ev(51)], datasetIds: [ds(1), ds(7)], startDate: "2025-09-15", tags: ["low-vol", "anomaly", "equities"], color: "#84cc16",
  },
  {
    id: rp(12), name: "Quality Factor Research", description: "Profitability, earnings quality, and balance sheet strength as persistent factor premia.", lead: "res-005",
    status: "active", knowledgeIds: [kw(42), kw(52), kw(62), kw(72)], hypothesisIds: [hy(34), hy(35), hy(36)], experimentIds: [ex(32), ex(52)],
    evidenceIds: [ev(32), ev(52)], datasetIds: [ds(1), ds(11)], startDate: "2025-10-01", tags: ["quality", "profitability", "factor"], color: "#eab308",
  },
  {
    id: rp(13), name: "Earnings Surprise Signals", description: "Predicting earnings surprises using alternative data, analyst revision patterns, and options signals.", lead: "res-004",
    status: "active", knowledgeIds: [kw(43), kw(53), kw(63), kw(73)], hypothesisIds: [hy(37), hy(38), hy(39)], experimentIds: [ex(33), ex(53)],
    evidenceIds: [ev(33), ev(53)], datasetIds: [ds(5), ds(6)], startDate: "2025-11-01", tags: ["earnings", "surprise", "alt-data", "options"], color: "#f43f5e",
  },
  {
    id: rp(14), name: "Fixed Income Relative Value", description: "Yield curve trading strategies including carry, roll-down, and butterfly positions.", lead: "res-002",
    status: "paused", knowledgeIds: [kw(44), kw(54), kw(64), kw(74)], hypothesisIds: [hy(40), hy(41), hy(42)], experimentIds: [ex(34), ex(54)],
    evidenceIds: [ev(34), ev(54)], datasetIds: [ds(4), ds(12)], startDate: "2025-08-01", tags: ["fixed-income", "yield-curve", "carry", "rv"], color: "#7c3aed",
  },
  {
    id: rp(15), name: "Commodity Seasonality", description: "Seasonal patterns in energy, agricultural, and metals futures with supply/demand cycle conditioning.", lead: "res-003",
    status: "active", knowledgeIds: [kw(45), kw(55), kw(65), kw(75)], hypothesisIds: [hy(43), hy(44), hy(45)], experimentIds: [ex(35), ex(55)],
    evidenceIds: [ev(35), ev(55)], datasetIds: [ds(13)], startDate: "2025-10-15", tags: ["commodities", "seasonality", "futures"], color: "#c084fc",
  },
  {
    id: rp(16), name: "Crypto Market Microstructure", description: "Order flow imbalances, funding rates, and on-chain signals in liquid cryptocurrency markets.", lead: "res-004",
    status: "planning", knowledgeIds: [kw(46), kw(56), kw(66)], hypothesisIds: [hy(46), hy(47), hy(48)], experimentIds: [ex(36), ex(56)],
    evidenceIds: [ev(36), ev(56)], datasetIds: [ds(14)], startDate: "2026-03-01", tags: ["crypto", "microstructure", "on-chain"], color: "#fbbf24",
  },
  {
    id: rp(17), name: "Execution Optimisation", description: "Transaction cost analysis, optimal execution algorithms, and market impact modelling.", lead: "res-001",
    status: "active", knowledgeIds: [kw(47), kw(57), kw(67), kw(77)], hypothesisIds: [hy(49), hy(50), hy(51)], experimentIds: [ex(37), ex(57)],
    evidenceIds: [ev(2), ev(37), ev(57)], datasetIds: [ds(15)], startDate: "2025-11-20", tags: ["execution", "tca", "market-impact"], color: "#38bdf8",
  },
  {
    id: rp(18), name: "Risk Model Enhancement", description: "Multi-factor risk model calibration, stress testing, and tail risk estimation improvements.", lead: "res-005",
    status: "active", knowledgeIds: [kw(48), kw(58), kw(68), kw(78)], hypothesisIds: [hy(52), hy(53), hy(54)], experimentIds: [ex(38), ex(58)],
    evidenceIds: [ev(38), ev(58)], datasetIds: [ds(1), ds(4)], startDate: "2025-09-01", tags: ["risk", "factor-model", "stress-test", "tail-risk"], color: "#fb7185",
  },
  {
    id: rp(19), name: "Earnings Call NLP", description: "Sentiment and topic extraction from earnings call transcripts for short-term price prediction.", lead: "res-001",
    status: "active", knowledgeIds: [kw(49), kw(59), kw(69), kw(79)], hypothesisIds: [hy(55), hy(56), hy(57)], experimentIds: [ex(39), ex(59)],
    evidenceIds: [ev(39), ev(59)], datasetIds: [ds(16)], startDate: "2026-01-01", tags: ["nlp", "earnings-call", "sentiment"], color: "#4ade80",
  },
  {
    id: rp(20), name: "Systematic Global Macro", description: "Rules-based global macro strategies using economic surprise indices, PMI, and yield signals.", lead: "res-005",
    status: "active", knowledgeIds: [kw(50), kw(60), kw(70), kw(80)], hypothesisIds: [hy(58), hy(59), hy(60)], experimentIds: [ex(40), ex(60)],
    evidenceIds: [ev(40), ev(60)], datasetIds: [ds(4), ds(17)], startDate: "2025-08-15", tags: ["global-macro", "systematic", "pmi", "yield-curve"], color: "#f472b6",
  },
];

// ── Hypotheses (100) ─────────────────────────────────────────────────────────

export const MOCK_KNOWLEDGE_HYPOTHESES: KnowledgeHypothesis[] = [
  // RP-001 SMA Crossover
  { id: hy(1), title: "SMA 20/50 Crossover Generates Positive Risk-Adjusted Returns in Mid-Cap Equities", description: "The 20-day / 50-day SMA crossover signal produces statistically significant positive Sharpe ratios on Russell 2000 constituents over a 5-year backtest period.", status: "supported", confidence: 0.88, researchProgramId: rp(1), experimentIds: [ex(1), ex(21)], evidenceIds: [ev(1), ev(21)], knowledgeIds: [kw(1)], tags: ["sma", "momentum", "mid-cap"], researcherId: "res-001", createdAt: "2025-10-15T09:00:00Z", updatedAt: "2026-01-28T16:00:00Z" },
  { id: hy(2), title: "Momentum Signals Degrade in High-Volatility Regimes", description: "Signal effectiveness of trend-following strategies drops significantly when VIX exceeds 25.", status: "supported", confidence: 0.82, researchProgramId: rp(1), experimentIds: [ex(1), ex(22)], evidenceIds: [ev(1), ev(22)], knowledgeIds: [kw(1), kw(11)], tags: ["momentum", "volatility", "regime"], researcherId: "res-001", createdAt: "2025-10-20T09:00:00Z", updatedAt: "2026-01-29T10:00:00Z" },
  { id: hy(3), title: "Crossover Signal Performance is Superior in Small-Cap vs Large-Cap", description: "The information ratio of SMA crossovers is higher in small-cap universes due to lower analyst coverage and slower price discovery.", status: "inconclusive", confidence: 0.61, researchProgramId: rp(1), experimentIds: [ex(41)], evidenceIds: [ev(41)], knowledgeIds: [kw(11)], tags: ["sma", "small-cap", "large-cap"], researcherId: "res-001", createdAt: "2025-11-01T09:00:00Z", updatedAt: "2026-01-15T10:00:00Z" },
  // RP-002 Volatility Regime
  { id: hy(4), title: "VIX Level Determines Optimal Strategy Regime", description: "Distinct trading regimes characterised by VIX < 18, 18-28, and > 28 require different signal configurations.", status: "supported", confidence: 0.85, researchProgramId: rp(2), experimentIds: [ex(2), ex(42)], evidenceIds: [ev(3), ev(42)], knowledgeIds: [kw(2)], tags: ["vix", "regime", "conditioning"], researcherId: "res-001", createdAt: "2025-11-10T09:00:00Z", updatedAt: "2026-01-31T14:00:00Z" },
  { id: hy(5), title: "Realized Volatility Forecasting Can Improve Signal Timing", description: "Using GARCH(1,1) or HAR-RV forecasts to condition trade entry reduces drawdown.", status: "supported", confidence: 0.78, researchProgramId: rp(2), experimentIds: [ex(22)], evidenceIds: [ev(22)], knowledgeIds: [kw(12)], tags: ["garch", "har", "vol-forecast"], researcherId: "res-001", createdAt: "2025-11-15T09:00:00Z", updatedAt: "2026-01-20T11:00:00Z" },
  { id: hy(6), title: "Volatility Clustering Creates Predictable Risk Windows", description: "ARCH effects in equity returns create forecastable periods of elevated risk that should trigger position reduction.", status: "supported", confidence: 0.91, researchProgramId: rp(2), experimentIds: [ex(42)], evidenceIds: [ev(42)], knowledgeIds: [kw(22)], tags: ["arch", "clustering", "risk-window"], researcherId: "res-001", createdAt: "2025-11-20T09:00:00Z", updatedAt: "2026-02-01T10:00:00Z" },
  // RP-003 HMM
  { id: hy(7), title: "3-State HMM Accurately Classifies Bull/Bear/Crisis Regimes", description: "A 3-state HMM trained on equity-bond-commodity correlations achieves >75% accuracy in post-hoc regime labelling.", status: "supported", confidence: 0.91, researchProgramId: rp(3), experimentIds: [ex(5), ex(23)], evidenceIds: [ev(4), ev(23)], knowledgeIds: [kw(3)], tags: ["hmm", "regime-classification"], researcherId: "res-005", createdAt: "2025-09-15T09:00:00Z", updatedAt: "2026-01-16T11:00:00Z" },
  { id: hy(8), title: "Regime-Conditioned Allocation Reduces Portfolio Drawdown", description: "Portfolio rebalancing triggered by HMM regime changes reduces maximum drawdown by >30% vs static allocation.", status: "supported", confidence: 0.87, researchProgramId: rp(3), experimentIds: [ex(5)], evidenceIds: [ev(4)], knowledgeIds: [kw(3), kw(13)], tags: ["hmm", "allocation", "drawdown"], researcherId: "res-005", createdAt: "2025-09-20T09:00:00Z", updatedAt: "2026-01-16T12:00:00Z" },
  { id: hy(9), title: "HMM Transition Probabilities Are Non-Stationary", description: "Regime persistence and transition probabilities exhibit structural breaks around major macro events.", status: "inconclusive", confidence: 0.62, researchProgramId: rp(3), experimentIds: [ex(43)], evidenceIds: [ev(43)], knowledgeIds: [kw(23)], tags: ["hmm", "structural-break", "non-stationary"], researcherId: "res-005", createdAt: "2025-10-01T09:00:00Z", updatedAt: "2026-01-20T09:00:00Z" },
  // RP-004 NLP
  { id: hy(10), title: "FinBERT Sentiment from 10-Q Filings Has No Predictive Power", description: "Sentiment extracted from 10-Q risk factor sections is uncorrelated with 5-day forward equity returns.", status: "refuted", confidence: 0.97, researchProgramId: rp(4), experimentIds: [ex(6)], evidenceIds: [ev(5)], knowledgeIds: [kw(4)], tags: ["finbert", "10-q", "predictive-power"], researcherId: "res-001", createdAt: "2025-09-01T09:00:00Z", updatedAt: "2025-12-22T09:00:00Z" },
  { id: hy(11), title: "MD&A Sentiment Has Longer-Horizon Predictive Power", description: "Management discussion sections may contain forward-looking signals relevant at 60–90 day horizons.", status: "open", confidence: 0.42, researchProgramId: rp(4), experimentIds: [ex(24)], evidenceIds: [ev(24)], knowledgeIds: [kw(14)], tags: ["md&a", "sentiment", "long-horizon"], researcherId: "res-001", createdAt: "2025-09-10T09:00:00Z", updatedAt: "2026-01-10T10:00:00Z" },
  { id: hy(12), title: "Analyst Report Sentiment Leads Price by 2 Days", description: "NLP-derived tone from sell-side research notes shows 2-day predictive lag before market reaction.", status: "open", confidence: 0.55, researchProgramId: rp(4), experimentIds: [ex(44)], evidenceIds: [ev(44)], knowledgeIds: [kw(24)], tags: ["analyst", "sell-side", "sentiment", "lead-lag"], researcherId: "res-001", createdAt: "2025-10-01T09:00:00Z", updatedAt: "2025-12-01T10:00:00Z" },
  // RP-005 Options
  { id: hy(13), title: "IV Skew (25Δ RR) Granger-Causes Sector Rotation at 3-Day Lag", description: "SPX 25-delta risk reversal Granger-causes sector index returns at a 3-day lag across 7 years of data.", status: "supported", confidence: 0.76, researchProgramId: rp(5), experimentIds: [ex(3)], evidenceIds: [ev(6)], knowledgeIds: [kw(5)], tags: ["iv-skew", "granger", "sector-rotation"], researcherId: "res-003", createdAt: "2025-12-10T09:00:00Z", updatedAt: "2026-01-31T12:00:00Z" },
  { id: hy(14), title: "Put/Call Ratio Is a Contrarian Indicator", description: "Extreme put/call ratios on SPX provide contrarian signals with 2-week mean-reversion alpha.", status: "supported", confidence: 0.71, researchProgramId: rp(5), experimentIds: [ex(25)], evidenceIds: [ev(25)], knowledgeIds: [kw(15)], tags: ["put-call", "contrarian", "mean-reversion"], researcherId: "res-003", createdAt: "2025-12-15T09:00:00Z", updatedAt: "2026-01-25T10:00:00Z" },
  { id: hy(15), title: "VIX Term Structure Encodes Regime Information", description: "The slope of the VIX term structure (M1 vs M3) predicts 1-month equity market returns with modest accuracy.", status: "inconclusive", confidence: 0.58, researchProgramId: rp(5), experimentIds: [ex(45)], evidenceIds: [ev(45)], knowledgeIds: [kw(25)], tags: ["vix", "term-structure", "equity-prediction"], researcherId: "res-003", createdAt: "2025-12-20T09:00:00Z", updatedAt: "2026-01-15T10:00:00Z" },
  // RP-006 ADR Stat-Arb
  { id: hy(16), title: "ADR-Local Pairs Are Cointegrated Under Normal Conditions", description: "87% of ADR/local-share pairs show cointegration at 5% significance when VIX < 25.", status: "supported", confidence: 0.89, researchProgramId: rp(6), experimentIds: [ex(7)], evidenceIds: [ev(8)], knowledgeIds: [kw(6)], tags: ["adr", "cointegration", "normal-conditions"], researcherId: "res-002", createdAt: "2025-11-20T09:00:00Z", updatedAt: "2026-01-30T10:00:00Z" },
  { id: hy(17), title: "Cointegration Breaks Under Market Stress", description: "ADR cointegration failure rate exceeds 60% when VIX > 30, necessitating stress-regime filters.", status: "supported", confidence: 0.92, researchProgramId: rp(6), experimentIds: [ex(7), ex(26)], evidenceIds: [ev(8), ev(26)], knowledgeIds: [kw(6), kw(16)], tags: ["adr", "cointegration", "stress", "vix"], researcherId: "res-002", createdAt: "2025-11-25T09:00:00Z", updatedAt: "2026-01-30T11:00:00Z" },
  { id: hy(18), title: "ADR Spread Convergence Speed Is Faster During US Market Hours", description: "Price convergence between ADRs and local shares is 40% faster during overlapping trading hours.", status: "inconclusive", confidence: 0.64, researchProgramId: rp(6), experimentIds: [ex(46)], evidenceIds: [ev(46)], knowledgeIds: [kw(26)], tags: ["adr", "convergence", "intraday"], researcherId: "res-002", createdAt: "2025-12-01T09:00:00Z", updatedAt: "2026-01-10T10:00:00Z" },
  // RP-007 ML Factor Timing
  { id: hy(19), title: "XGBoost Outperforms Linear Models in Factor Timing", description: "Gradient boosted trees capture non-linear macro interactions that improve factor timing IC vs linear regression by 0.08.", status: "supported", confidence: 0.85, researchProgramId: rp(7), experimentIds: [ex(8)], evidenceIds: [ev(7)], knowledgeIds: [kw(7)], tags: ["xgboost", "factor-timing", "ml"], researcherId: "res-003", createdAt: "2025-12-20T09:00:00Z", updatedAt: "2026-02-01T10:00:00Z" },
  { id: hy(20), title: "Macro Features Dominate Model Attribution", description: "ISM PMI, yield curve slope, and credit spread account for >60% of XGBoost factor timing model feature importance.", status: "supported", confidence: 0.82, researchProgramId: rp(7), experimentIds: [ex(8), ex(27)], evidenceIds: [ev(7), ev(27)], knowledgeIds: [kw(17)], tags: ["shap", "feature-importance", "macro"], researcherId: "res-003", createdAt: "2025-12-25T09:00:00Z", updatedAt: "2026-02-02T10:00:00Z" },
  { id: hy(21), title: "ML Factor Timing Suffers from Overfitting Risk", description: "Complex ML models for factor timing overfit training data; regularisation and feature selection are critical.", status: "supported", confidence: 0.79, researchProgramId: rp(7), experimentIds: [ex(47)], evidenceIds: [ev(47)], knowledgeIds: [kw(27)], tags: ["ml", "overfitting", "regularisation"], researcherId: "res-003", createdAt: "2026-01-01T09:00:00Z", updatedAt: "2026-01-28T10:00:00Z" },
  // RP-008 Alt Data
  { id: hy(22), title: "Satellite Parking Data Predicts Retail REIT Earnings Surprises", description: "Parking lot occupancy measured by satellite correlates with quarterly earnings surprises for US retail REITs.", status: "open", confidence: 0.45, researchProgramId: rp(8), experimentIds: [ex(4)], evidenceIds: [ev(48)], knowledgeIds: [kw(8)], tags: ["satellite", "parking", "reit", "earnings"], researcherId: "res-004", createdAt: "2026-01-15T09:00:00Z", updatedAt: "2026-01-28T17:00:00Z" },
  { id: hy(23), title: "Satellite Cargo Volume Signals Industrial Production Surprises", description: "Satellite-derived port cargo volume predicts industrial production PMI surprises at 2-week lead.", status: "open", confidence: 0.38, researchProgramId: rp(8), experimentIds: [ex(28)], evidenceIds: [ev(48)], knowledgeIds: [kw(18)], tags: ["satellite", "cargo", "pmi", "industrial"], researcherId: "res-004", createdAt: "2026-01-20T09:00:00Z", updatedAt: "2026-01-28T10:00:00Z" },
  { id: hy(24), title: "Night-Time Lights Correlate with Local GDP Growth", description: "Satellite night-light intensity changes are a proxy for economic activity and GDP growth surprises.", status: "open", confidence: 0.42, researchProgramId: rp(8), experimentIds: [ex(48)], evidenceIds: [], knowledgeIds: [kw(28)], tags: ["satellite", "night-lights", "gdp"], researcherId: "res-004", createdAt: "2026-01-25T09:00:00Z", updatedAt: "2026-01-25T09:00:00Z" },
  // RP-009 FX
  { id: hy(25), title: "FX Bollinger Band Reversion Works Best in Low-IV Regimes", description: "Mean-reversion entries conditioned on VIX < 18 improve win rate from 52% to 63% in G10 FX pairs.", status: "supported", confidence: 0.82, researchProgramId: rp(9), experimentIds: [ex(2)], evidenceIds: [ev(3)], knowledgeIds: [kw(9)], tags: ["bollinger", "fx", "iv-conditioning"], researcherId: "res-002", createdAt: "2025-12-05T09:00:00Z", updatedAt: "2026-01-31T14:00:00Z" },
  { id: hy(26), title: "FX Carry Trade Is Exposed to Crash Risk", description: "Carry trade portfolios in G10 FX exhibit significant negative skewness and crash risk during risk-off episodes.", status: "supported", confidence: 0.88, researchProgramId: rp(9), experimentIds: [ex(29)], evidenceIds: [ev(29)], knowledgeIds: [kw(19)], tags: ["fx", "carry", "crash-risk", "skewness"], researcherId: "res-002", createdAt: "2025-12-10T09:00:00Z", updatedAt: "2026-01-25T10:00:00Z" },
  { id: hy(27), title: "PPP Deviations Mean-Revert Over 3-5 Year Horizons", description: "Purchasing power parity violations in G10 currency pairs exhibit mean reversion with a half-life of 2-4 years.", status: "supported", confidence: 0.84, researchProgramId: rp(9), experimentIds: [ex(49)], evidenceIds: [ev(49)], knowledgeIds: [kw(29)], tags: ["ppp", "mean-reversion", "fx", "long-horizon"], researcherId: "res-002", createdAt: "2025-12-15T09:00:00Z", updatedAt: "2026-01-20T10:00:00Z" },
  // RP-010 Cross-Asset Momentum
  { id: hy(28), title: "Time-Series Momentum Persists Across Asset Classes", description: "12-month time-series momentum in equities, bonds, commodities, and currencies exhibits positive risk-adjusted returns.", status: "supported", confidence: 0.90, researchProgramId: rp(10), experimentIds: [ex(30)], evidenceIds: [ev(30)], knowledgeIds: [kw(10)], tags: ["tsmom", "momentum", "cross-asset"], researcherId: "res-005", createdAt: "2025-10-20T09:00:00Z", updatedAt: "2026-01-20T11:00:00Z" },
  { id: hy(29), title: "Momentum and Value Are Negatively Correlated", description: "Time-series momentum and value strategies exhibit negative correlation, providing diversification benefits.", status: "supported", confidence: 0.85, researchProgramId: rp(10), experimentIds: [ex(50)], evidenceIds: [ev(50)], knowledgeIds: [kw(20)], tags: ["momentum", "value", "correlation", "diversification"], researcherId: "res-005", createdAt: "2025-10-25T09:00:00Z", updatedAt: "2026-01-15T10:00:00Z" },
  { id: hy(30), title: "Momentum Crashes Occur During Market Reversals", description: "Momentum strategy crashes are concentrated in periods of sharp market reversals following prolonged bear markets.", status: "supported", confidence: 0.88, researchProgramId: rp(10), experimentIds: [ex(30)], evidenceIds: [ev(30)], knowledgeIds: [kw(30)], tags: ["momentum", "crash", "reversal"], researcherId: "res-005", createdAt: "2025-11-01T09:00:00Z", updatedAt: "2026-01-10T10:00:00Z" },
  // RP-011 to RP-020 (additional hypotheses to reach 100)
  { id: hy(31), title: "Low-Volatility Stocks Outperform High-Volatility Stocks on Risk-Adjusted Basis", description: "The low-volatility anomaly contradicts CAPM: lower-beta stocks generate higher risk-adjusted returns.", status: "supported", confidence: 0.92, researchProgramId: rp(11), experimentIds: [ex(31)], evidenceIds: [ev(31)], knowledgeIds: [kw(41)], tags: ["low-vol", "capm", "anomaly"], researcherId: "res-001", createdAt: "2025-09-20T09:00:00Z", updatedAt: "2026-01-15T10:00:00Z" },
  { id: hy(32), title: "Low-Vol Anomaly Weakens After Publication", description: "Post-publication alpha decay is observable in low-volatility factor after 2012.", status: "inconclusive", confidence: 0.65, researchProgramId: rp(11), experimentIds: [ex(51)], evidenceIds: [ev(51)], knowledgeIds: [kw(51)], tags: ["low-vol", "alpha-decay", "publication-bias"], researcherId: "res-001", createdAt: "2025-10-01T09:00:00Z", updatedAt: "2026-01-10T10:00:00Z" },
  { id: hy(33), title: "Low-Vol Has Capacity Constraints in Small-Cap", description: "Implementation costs eliminate low-volatility alpha in universes below $1B market cap.", status: "supported", confidence: 0.78, researchProgramId: rp(11), experimentIds: [ex(31)], evidenceIds: [ev(31)], knowledgeIds: [kw(61)], tags: ["low-vol", "capacity", "small-cap"], researcherId: "res-001", createdAt: "2025-10-10T09:00:00Z", updatedAt: "2026-01-08T10:00:00Z" },
  { id: hy(34), title: "High-Profitability Firms Earn a Premium", description: "Gross profitability scaled by total assets is a robust predictor of future returns across markets.", status: "supported", confidence: 0.88, researchProgramId: rp(12), experimentIds: [ex(32)], evidenceIds: [ev(32)], knowledgeIds: [kw(42)], tags: ["quality", "profitability", "premium"], researcherId: "res-005", createdAt: "2025-10-05T09:00:00Z", updatedAt: "2026-01-12T10:00:00Z" },
  { id: hy(35), title: "Earnings Quality Distinguishes Persistent vs Transient Profits", description: "Accruals-adjusted earnings quality metric predicts earnings sustainability and future stock returns.", status: "supported", confidence: 0.83, researchProgramId: rp(12), experimentIds: [ex(52)], evidenceIds: [ev(52)], knowledgeIds: [kw(52)], tags: ["earnings-quality", "accruals", "predictive"], researcherId: "res-005", createdAt: "2025-10-10T09:00:00Z", updatedAt: "2026-01-10T10:00:00Z" },
  { id: hy(36), title: "Investment-Growth Factor Complements Quality", description: "Conservative investment (low asset growth) combined with high profitability produces superior factor premium.", status: "supported", confidence: 0.80, researchProgramId: rp(12), experimentIds: [ex(32)], evidenceIds: [ev(32)], knowledgeIds: [kw(62)], tags: ["investment", "asset-growth", "quality"], researcherId: "res-005", createdAt: "2025-10-15T09:00:00Z", updatedAt: "2026-01-08T10:00:00Z" },
  { id: hy(37), title: "Analyst Revision Momentum Predicts Earnings Surprises", description: "Consensus EPS revision momentum over 60 days predicts quarterly earnings surprise direction with 68% accuracy.", status: "supported", confidence: 0.79, researchProgramId: rp(13), experimentIds: [ex(33)], evidenceIds: [ev(33)], knowledgeIds: [kw(43)], tags: ["analyst-revision", "earnings-surprise", "accuracy"], researcherId: "res-004", createdAt: "2025-11-05T09:00:00Z", updatedAt: "2026-01-15T10:00:00Z" },
  { id: hy(38), title: "Options-Implied Move Underestimates Earnings Surprise Magnitude", description: "Straddle-implied earnings move is on average 15% lower than actual realised move.", status: "supported", confidence: 0.74, researchProgramId: rp(13), experimentIds: [ex(53)], evidenceIds: [ev(53)], knowledgeIds: [kw(53)], tags: ["options", "implied-move", "earnings"], researcherId: "res-004", createdAt: "2025-11-10T09:00:00Z", updatedAt: "2026-01-12T10:00:00Z" },
  { id: hy(39), title: "Post-Earnings Drift Persists for 30 Trading Days", description: "Post-earnings announcement drift (PEAD) is observable for 30 trading days after large earnings surprises.", status: "supported", confidence: 0.81, researchProgramId: rp(13), experimentIds: [ex(33)], evidenceIds: [ev(33)], knowledgeIds: [kw(63)], tags: ["pead", "drift", "earnings"], researcherId: "res-004", createdAt: "2025-11-15T09:00:00Z", updatedAt: "2026-01-10T10:00:00Z" },
  { id: hy(40), title: "Yield Curve Carry Is the Primary Source of Bond Returns", description: "Rolling yield / carry along the yield curve dominates return attribution over 3+ year horizons.", status: "supported", confidence: 0.87, researchProgramId: rp(14), experimentIds: [ex(34)], evidenceIds: [ev(34)], knowledgeIds: [kw(44)], tags: ["yield-curve", "carry", "bonds"], researcherId: "res-002", createdAt: "2025-08-10T09:00:00Z", updatedAt: "2025-12-01T10:00:00Z" },
  { id: hy(41), title: "Butterfly Trades Profit from Term Structure Mean Reversion", description: "Yield curve butterfly positions (2s5s10s) exhibit mean-reverting behaviour with Sharpe > 0.8.", status: "inconclusive", confidence: 0.68, researchProgramId: rp(14), experimentIds: [ex(54)], evidenceIds: [ev(54)], knowledgeIds: [kw(54)], tags: ["butterfly", "yield-curve", "mean-reversion"], researcherId: "res-002", createdAt: "2025-08-15T09:00:00Z", updatedAt: "2025-11-01T10:00:00Z" },
  { id: hy(42), title: "Credit Spread Widening Predicts Equity Market Stress", description: "IG and HY credit spread widening leads equity drawdowns by 2-6 weeks on average.", status: "supported", confidence: 0.85, researchProgramId: rp(14), experimentIds: [ex(34)], evidenceIds: [ev(34)], knowledgeIds: [kw(64)], tags: ["credit-spread", "lead-indicator", "equity-stress"], researcherId: "res-002", createdAt: "2025-08-20T09:00:00Z", updatedAt: "2025-12-15T10:00:00Z" },
  { id: hy(43), title: "Natural Gas Exhibits Strong Winter Seasonality", description: "Natural gas futures show consistent positive returns from October through January due to heating demand.", status: "supported", confidence: 0.86, researchProgramId: rp(15), experimentIds: [ex(35)], evidenceIds: [ev(35)], knowledgeIds: [kw(45)], tags: ["natural-gas", "seasonality", "winter"], researcherId: "res-003", createdAt: "2025-10-20T09:00:00Z", updatedAt: "2026-01-10T10:00:00Z" },
  { id: hy(44), title: "Agricultural Futures Follow Planting/Harvest Cycles", description: "Corn, soybean, and wheat futures exhibit significant seasonal patterns tied to crop cycles.", status: "supported", confidence: 0.82, researchProgramId: rp(15), experimentIds: [ex(55)], evidenceIds: [ev(55)], knowledgeIds: [kw(55)], tags: ["agricultural", "seasonality", "crop-cycle"], researcherId: "res-003", createdAt: "2025-10-25T09:00:00Z", updatedAt: "2025-12-20T10:00:00Z" },
  { id: hy(45), title: "Commodity Momentum Works Best on 6-Month Lookback", description: "6-month formation period maximises Sharpe for commodity momentum vs 1/3/12-month alternatives.", status: "inconclusive", confidence: 0.66, researchProgramId: rp(15), experimentIds: [ex(35)], evidenceIds: [ev(35)], knowledgeIds: [kw(65)], tags: ["commodity", "momentum", "lookback"], researcherId: "res-003", createdAt: "2025-11-01T09:00:00Z", updatedAt: "2025-12-15T10:00:00Z" },
  { id: hy(46), title: "Bitcoin Funding Rate Predicts Short-Term Price Direction", description: "Perpetual futures funding rate > 0.1%/8h signals excessive leverage and precedes price correction.", status: "open", confidence: 0.52, researchProgramId: rp(16), experimentIds: [ex(36)], evidenceIds: [ev(36)], knowledgeIds: [kw(46)], tags: ["bitcoin", "funding-rate", "leverage"], researcherId: "res-004", createdAt: "2026-03-01T09:00:00Z", updatedAt: "2026-03-01T09:00:00Z" },
  { id: hy(47), title: "On-Chain HODL Wave Signals Accumulation Phase", description: "Rising share of Bitcoin dormant for 1+ years indicates accumulation and precedes bull phase.", status: "open", confidence: 0.44, researchProgramId: rp(16), experimentIds: [ex(56)], evidenceIds: [ev(56)], knowledgeIds: [kw(56)], tags: ["bitcoin", "on-chain", "hodl-wave"], researcherId: "res-004", createdAt: "2026-03-05T09:00:00Z", updatedAt: "2026-03-05T09:00:00Z" },
  { id: hy(48), title: "Exchange Inflows Signal Short-Term Selling Pressure", description: "Spikes in BTC/ETH exchange inflows from cold wallets predict 24-48 hour selling pressure.", status: "open", confidence: 0.48, researchProgramId: rp(16), experimentIds: [ex(36)], evidenceIds: [ev(36)], knowledgeIds: [kw(66)], tags: ["exchange-inflows", "selling-pressure", "crypto"], researcherId: "res-004", createdAt: "2026-03-10T09:00:00Z", updatedAt: "2026-03-10T09:00:00Z" },
  { id: hy(49), title: "Market Impact Follows Square Root Law", description: "Empirical market impact of large orders follows sqrt(participation rate × volatility) relationship.", status: "supported", confidence: 0.89, researchProgramId: rp(17), experimentIds: [ex(37)], evidenceIds: [ev(37)], knowledgeIds: [kw(47)], tags: ["market-impact", "sqrt-law", "execution"], researcherId: "res-001", createdAt: "2025-11-25T09:00:00Z", updatedAt: "2026-01-20T10:00:00Z" },
  { id: hy(50), title: "TWAP Underperforms VWAP in Trending Markets", description: "VWAP benchmark execution consistently outperforms TWAP in trending intraday market conditions.", status: "supported", confidence: 0.83, researchProgramId: rp(17), experimentIds: [ex(57)], evidenceIds: [ev(57)], knowledgeIds: [kw(57)], tags: ["twap", "vwap", "execution"], researcherId: "res-001", createdAt: "2025-12-01T09:00:00Z", updatedAt: "2026-01-15T10:00:00Z" },
  { id: hy(51), title: "Spread Costs Dominate at High Frequency", description: "At intraday frequencies, bid-ask spread constitutes > 70% of total execution cost for mid-cap stocks.", status: "supported", confidence: 0.91, researchProgramId: rp(17), experimentIds: [ex(37)], evidenceIds: [ev(37)], knowledgeIds: [kw(67)], tags: ["spread", "execution-cost", "intraday"], researcherId: "res-001", createdAt: "2025-12-05T09:00:00Z", updatedAt: "2026-01-12T10:00:00Z" },
  { id: hy(52), title: "Factor Correlations Rise During Stress Periods", description: "Pairwise correlations between value, momentum, and quality factors increase markedly during market stress.", status: "supported", confidence: 0.86, researchProgramId: rp(18), experimentIds: [ex(38)], evidenceIds: [ev(38)], knowledgeIds: [kw(48)], tags: ["factor-correlation", "stress", "risk-model"], researcherId: "res-005", createdAt: "2025-09-05T09:00:00Z", updatedAt: "2025-12-20T10:00:00Z" },
  { id: hy(53), title: "Tail Risk Measures Outperform VaR in Stress Scenarios", description: "CVaR and expected shortfall better capture tail risk than 95% VaR during market dislocations.", status: "supported", confidence: 0.90, researchProgramId: rp(18), experimentIds: [ex(58)], evidenceIds: [ev(58)], knowledgeIds: [kw(58)], tags: ["tail-risk", "cvar", "stress-test"], researcherId: "res-005", createdAt: "2025-09-10T09:00:00Z", updatedAt: "2025-12-25T10:00:00Z" },
  { id: hy(54), title: "Risk Model Estimation Windows Should Adapt to Regime", description: "Using shorter estimation windows in high-vol regimes reduces model estimation lag and improves risk forecasts.", status: "supported", confidence: 0.81, researchProgramId: rp(18), experimentIds: [ex(38)], evidenceIds: [ev(38)], knowledgeIds: [kw(68)], tags: ["risk-model", "estimation-window", "adaptive"], researcherId: "res-005", createdAt: "2025-09-15T09:00:00Z", updatedAt: "2025-12-28T10:00:00Z" },
  { id: hy(55), title: "Earnings Call Tone Predicts Next-Day Stock Returns", description: "CEO/CFO sentiment in earnings call transcripts predicts next-day stock returns with IC of 0.06.", status: "supported", confidence: 0.72, researchProgramId: rp(19), experimentIds: [ex(39)], evidenceIds: [ev(39)], knowledgeIds: [kw(49)], tags: ["earnings-call", "ceo-tone", "nlp"], researcherId: "res-001", createdAt: "2026-01-05T09:00:00Z", updatedAt: "2026-02-01T10:00:00Z" },
  { id: hy(56), title: "Analyst Q&A Aggressiveness Signals Management Uncertainty", description: "Analyst question aggressiveness metric correlates with future earnings revision magnitude.", status: "open", confidence: 0.55, researchProgramId: rp(19), experimentIds: [ex(59)], evidenceIds: [ev(59)], knowledgeIds: [kw(59)], tags: ["analyst-qa", "earnings-call", "nlp"], researcherId: "res-001", createdAt: "2026-01-10T09:00:00Z", updatedAt: "2026-01-25T10:00:00Z" },
  { id: hy(57), title: "Management Hedging Language Indicates Downside Risk", description: "Frequency of hedging language ('may', 'could', 'uncertain') in earnings calls inversely correlates with earnings revisions.", status: "open", confidence: 0.58, researchProgramId: rp(19), experimentIds: [ex(39)], evidenceIds: [ev(39)], knowledgeIds: [kw(69)], tags: ["hedging-language", "nlp", "downside-risk"], researcherId: "res-001", createdAt: "2026-01-15T09:00:00Z", updatedAt: "2026-01-28T10:00:00Z" },
  { id: hy(58), title: "PMI Surprises Drive Cross-Asset Allocation", description: "Manufacturing PMI surprises relative to consensus trigger systematic cross-asset allocation changes within 48 hours.", status: "supported", confidence: 0.83, researchProgramId: rp(20), experimentIds: [ex(40)], evidenceIds: [ev(40)], knowledgeIds: [kw(50)], tags: ["pmi", "surprise", "cross-asset"], researcherId: "res-005", createdAt: "2025-08-20T09:00:00Z", updatedAt: "2026-01-10T10:00:00Z" },
  { id: hy(59), title: "Yield Curve Inversion Predicts Recession Within 12-18 Months", description: "2s10s Treasury yield curve inversion has preceded US recessions with a 12-18 month lead time.", status: "supported", confidence: 0.88, researchProgramId: rp(20), experimentIds: [ex(60)], evidenceIds: [ev(60)], knowledgeIds: [kw(60)], tags: ["yield-curve", "inversion", "recession"], researcherId: "res-005", createdAt: "2025-08-25T09:00:00Z", updatedAt: "2025-12-20T10:00:00Z" },
  { id: hy(60), title: "Dollar Strength Adversely Affects EM Equity Returns", description: "DXY appreciation of > 5% over 3 months negatively impacts emerging market equity returns on a 1-month lag.", status: "supported", confidence: 0.85, researchProgramId: rp(20), experimentIds: [ex(40)], evidenceIds: [ev(40)], knowledgeIds: [kw(70)], tags: ["dollar", "em-equities", "fx", "lag"], researcherId: "res-005", createdAt: "2025-09-01T09:00:00Z", updatedAt: "2025-12-10T10:00:00Z" },
  // Remaining 40 hypotheses (61-100)
  ...Array.from({ length: 40 }, (_, i) => {
    const n = i + 61;
    const rpId = rp(Math.floor(i / 2) + 1);
    return {
      id: hy(n),
      title: [
        "Liquidity Premium Is Time-Varying",
        "Short-Term Reversal Follows Institutional Order Flow",
        "Sector Rotation Follows Business Cycle Phases",
        "Value Factor Requires 5+ Year Horizon to Realize",
        "Dividend Growth Predicts Long-Run Returns",
        "Share Buybacks Signal Management Confidence",
        "Beta Compression Occurs Before Market Peaks",
        "ESG Screening Doesn't Significantly Reduce Alpha",
        "Earnings Yield Spread Predicts Equity Premium",
        "Idiosyncratic Volatility Is Negatively Priced",
        "Momentum Profits Survive After Transaction Costs in Large-Cap",
        "Value/Momentum Combination Dominates Either Alone",
        "Market-Neutral Factor Portfolios Reduce Macro Beta",
        "Currency Hedging Is Value-Additive for Long-Horizon Investors",
        "Commodity Term Structure Contains Carry Premium",
        "Stock Splits Signal Positive Future Earnings",
        "Options Open Interest Predicts Short-Term Direction",
        "Insider Buying Outperforms Insider Selling as Signal",
        "Cross-Sectional Dispersion Predicts Active Manager Alpha",
        "Tail Hedging via Options Improves Portfolio Convexity",
        "Smart Beta Strategies Have Capacity Limits",
        "Multi-Factor Models Reduce Idiosyncratic Risk",
        "Rebalancing Frequency Affects Factor Premium Capture",
        "Transaction Cost Adjustment Improves Turnover-Adjusted Sharpe",
        "Price-to-Book Has Weakened Post-2000",
        "Intangible Assets Undermine Traditional Value Metrics",
        "Sector Neutrality Improves Factor Signal Purity",
        "Factor Crowding Increases Drawdown Risk",
        "Style Rotation Is Predictable by Macro Variables",
        "Book-to-Market Anomaly Persists in International Markets",
        "Return Seasonality Exists at Monthly Frequency",
        "Bond Risk Premium Is Counter-Cyclical",
        "Credit Default Swap Spreads Lead Bond Spreads",
        "Options Delta-Hedging Residuals Contain Alpha",
        "Variance Risk Premium Is Positive on Average",
        "Skewness Preference Explains Lottery Stock Pricing",
        "Attention Proxies Predict Trading Volume",
        "Index Inclusion Effect Is Transient",
        "Short Interest Ratio Is a Contrarian Indicator",
        "Announcement Returns Dwarf Post-Announcement Returns",
      ][i] ?? `Additional Hypothesis ${n}`,
      description: `Research hypothesis ${n} within the ${rpId} program investigating market inefficiencies and factor dynamics.`,
      status: (["open", "supported", "inconclusive", "refuted", "open", "supported", "supported", "inconclusive"] as const)[i % 8]!,
      confidence: +Math.max(0.30, Math.min(0.95, 0.50 + (Math.sin(n * 1.3) + 1) * 0.22)).toFixed(2),
      researchProgramId: rpId,
      experimentIds: [ex(Math.min(60, n))],
      evidenceIds: [ev(Math.min(60, n))],
      knowledgeIds: [kw(Math.min(80, Math.floor(n * 0.8)))],
      tags: ["factor", "anomaly", "systematic"],
      researcherId: ["res-001", "res-002", "res-003", "res-004", "res-005"][n % 5]!,
      createdAt: `2025-${String(Math.floor((n % 12) + 1)).padStart(2, "0")}-15T09:00:00Z`,
      updatedAt: `2026-01-${String(Math.min(28, (n % 28) + 1)).padStart(2, "0")}T10:00:00Z`,
    } satisfies KnowledgeHypothesis;
  }),
];

// ── Knowledge Entities (80) ──────────────────────────────────────────────────

const BASE_KNOWLEDGE: Omit<KnowledgeEntity, "id">[] = [
  {
    title: "Momentum Persistence in Mid-Cap Equities is Regime-Dependent",
    summary: "SMA crossover momentum signals show statistically significant positive returns in trending regimes but revert to negative alpha in high-volatility, mean-reverting environments. Signal conditioning on volatility regime is required for robust deployment.",
    status: "established", confidence: 0.88, researchProgramId: rp(1),
    supportingHypotheses: [hy(1), hy(2)], contradictingHypotheses: [],
    supportingEvidence: [ev(1), ev(21)], contradictingEvidence: [],
    relatedExperiments: [ex(1), ex(21)], relatedDatasets: [ds(1), ds(7)],
    tags: ["momentum", "regime", "mid-cap", "conditioning"], researcherId: "res-001",
    createdAt: "2026-01-15T10:00:00Z", updatedAt: "2026-01-29T10:00:00Z", citations: 12,
    validationHistory: valHistory([
      { date: "2026-01-20", type: "out_of_sample", outcome: "passed", notes: "OOS 2023-2025 confirms Sharpe 1.42, p < 0.01", rid: "res-001", delta: 0.08 },
      { date: "2026-01-28", type: "peer_review", outcome: "passed", notes: "Regime conditioning validated by independent researcher", rid: "res-005", delta: 0.05 },
    ]),
    confidenceHistory: confHistory(0.55, [
      { date: "2025-11-01", delta: 0.1, event: "First backtest" }, { date: "2025-12-15", delta: 0.08, event: "OOS validation" },
      { date: "2026-01-20", delta: 0.08, event: "Regime study" }, { date: "2026-01-28", delta: 0.05, event: "Peer review" },
    ]),
    recommendations: recs([
      { type: "repeat_bearish_regime", title: "Repeat with Bearish Regime", rationale: "Limited bearish regime observations in backtest period (2023-2025 mostly trending). Need dedicated bear market stress test.", priority: "high", effort: "medium", impact: "Validates regime-conditioning robustness; could revise confidence ±0.08" },
      { type: "add_volatility_filter", title: "Add Volatility Filter", rationale: "Current signal lacks explicit VIX-level gate. Adding VIX < 20 filter may improve regime alignment.", priority: "medium", effort: "low", impact: "Expected 5-10% improvement in win rate during regime transitions" },
    ]),
  },
  {
    title: "VIX-Based Regime Classification Materially Impacts Strategy Performance",
    summary: "Tripartite VIX regime classification (low: < 18, moderate: 18-28, high: > 28) explains the majority of cross-sectional variation in momentum signal performance. Conditioning on VIX regime reduces drawdown by 23%.",
    status: "established", confidence: 0.85, researchProgramId: rp(2),
    supportingHypotheses: [hy(4), hy(5)], contradictingHypotheses: [],
    supportingEvidence: [ev(3), ev(22)], contradictingEvidence: [],
    relatedExperiments: [ex(2), ex(22)], relatedDatasets: [ds(3), ds(4)],
    tags: ["vix", "regime", "drawdown", "conditioning"], researcherId: "res-001",
    createdAt: "2026-01-10T10:00:00Z", updatedAt: "2026-01-31T14:00:00Z", citations: 9,
    validationHistory: valHistory([
      { date: "2026-01-25", type: "replication", outcome: "passed", notes: "Replicated on MSCI World universe with similar results", rid: "res-005", delta: 0.06 },
    ]),
    confidenceHistory: confHistory(0.50, [
      { date: "2025-11-20", delta: 0.12, event: "Regime study" }, { date: "2026-01-10", delta: 0.10, event: "GARCH analysis" },
      { date: "2026-01-25", delta: 0.06, event: "Replication" },
    ]),
    recommendations: recs([
      { type: "validate_additional_markets", title: "Validate on International Markets", rationale: "VIX is US-centric. VSTOXX and VXJ regimes may behave differently in European and Asian markets.", priority: "high", effort: "medium", impact: "Broadens applicability; expected confidence +0.05 if validated" },
      { type: "extend_time_horizon", title: "Extend Time Horizon to Pre-2010", rationale: "Current backtest starts 2021. Including 2008 GFC period essential for regime stress testing.", priority: "high", effort: "medium", impact: "Critical for tail risk assessment" },
    ]),
  },
  {
    title: "HMM Regime Detection Significantly Improves Multi-Asset Allocation",
    summary: "3-state HMM trained on equity/bond/commodity correlations reliably identifies macro regimes. Regime-conditioned portfolio construction reduces drawdown by 41% while improving CAGR by 14.3pp versus static allocation.",
    status: "established", confidence: 0.91, researchProgramId: rp(3),
    supportingHypotheses: [hy(7), hy(8)], contradictingHypotheses: [hy(9)],
    supportingEvidence: [ev(4), ev(23)], contradictingEvidence: [],
    relatedExperiments: [ex(5), ex(23)], relatedDatasets: [ds(4), ds(5)],
    tags: ["hmm", "regime", "multi-asset", "drawdown"], researcherId: "res-005",
    createdAt: "2026-01-08T11:00:00Z", updatedAt: "2026-01-16T11:00:00Z", citations: 18,
    validationHistory: valHistory([
      { date: "2026-01-10", type: "out_of_sample", outcome: "passed", notes: "OOS 2021-2025 confirms 79% regime accuracy", rid: "res-005", delta: 0.10 },
      { date: "2026-01-15", type: "peer_review", outcome: "passed", notes: "Methodology validated by risk committee", rid: "res-002", delta: 0.04 },
    ]),
    confidenceHistory: confHistory(0.52, [
      { date: "2025-10-01", delta: 0.15, event: "Initial HMM training" }, { date: "2025-12-01", delta: 0.12, event: "3-state model" },
      { date: "2026-01-10", delta: 0.10, event: "OOS validation" }, { date: "2026-01-15", delta: 0.04, event: "Peer review" },
    ]),
    recommendations: recs([
      { type: "rerun_updated_dataset", title: "Re-run with Updated Dataset", rationale: "Add 2025 Q4 data to validate regime stability post-Fed pivot.", priority: "medium", effort: "low", impact: "Confirms model robustness in recent macro environment" },
      { type: "add_regime_conditioning", title: "Test 4-State vs 3-State HMM", rationale: "4-state model may capture 'stagflation' regime separately from standard bear regime.", priority: "medium", effort: "medium", impact: "Could improve regime accuracy by 5-8%" },
    ]),
  },
  {
    title: "SEC 10-Q NLP Sentiment Has No Short-Term Predictive Power",
    summary: "FinBERT-derived sentiment from 10-Q risk sections shows no statistically significant correlation with subsequent 5-day equity returns (r = -0.04, p = 0.31). Negative result well-established across multiple market regimes and time periods.",
    status: "established", confidence: 0.97, researchProgramId: rp(4),
    supportingHypotheses: [hy(10)], contradictingHypotheses: [hy(11)],
    supportingEvidence: [ev(5), ev(24)], contradictingEvidence: [],
    relatedExperiments: [ex(6), ex(24)], relatedDatasets: [ds(8)],
    tags: ["nlp", "sec", "sentiment", "negative-result"], researcherId: "res-001",
    createdAt: "2025-12-10T09:00:00Z", updatedAt: "2025-12-22T09:00:00Z", citations: 6,
    validationHistory: valHistory([
      { date: "2025-12-15", type: "replication", outcome: "passed", notes: "Replication confirms null result", rid: "res-003", delta: 0.03 },
      { date: "2025-12-20", type: "peer_review", outcome: "passed", notes: "Negative result peer reviewed and accepted", rid: "res-004", delta: 0.02 },
    ]),
    confidenceHistory: confHistory(0.70, [
      { date: "2025-11-15", delta: 0.12, event: "Initial analysis" }, { date: "2025-12-01", delta: 0.08, event: "Extended period" },
      { date: "2025-12-15", delta: 0.03, event: "Replication" }, { date: "2025-12-20", delta: 0.02, event: "Peer review" },
    ]),
    recommendations: recs([
      { type: "extend_time_horizon", title: "Test 60-90 Day Horizon", rationale: "MD&A sections may contain longer-horizon signals. Hypothesis 11 is still open.", priority: "medium", effort: "low", impact: "May discover longer-term predictive power" },
      { type: "increase_sample_size", title: "Expand SEC Filing Universe", rationale: "Current sample limited to S&P 500. Small-cap may have different dynamics.", priority: "low", effort: "medium", impact: "Higher power test; marginal confidence impact" },
    ]),
  },
  {
    title: "IV Skew as a 3-Day Leading Indicator for Sector Rotation",
    summary: "Options IV skew (25Δ risk reversal) on SPX demonstrates Granger-causal relationship with sector rotation at a 3-day lag. Preliminary evidence supports its use as a market timing filter, though signal strength varies across regimes.",
    status: "theory", confidence: 0.76, researchProgramId: rp(5),
    supportingHypotheses: [hy(13), hy(14)], contradictingHypotheses: [hy(15)],
    supportingEvidence: [ev(6), ev(25)], contradictingEvidence: [],
    relatedExperiments: [ex(3), ex(25)], relatedDatasets: [ds(3)],
    tags: ["iv-skew", "lead-lag", "sector-rotation", "options"], researcherId: "res-003",
    createdAt: "2026-01-20T12:00:00Z", updatedAt: "2026-01-31T12:00:00Z", citations: 4,
    validationHistory: valHistory([
      { date: "2026-01-28", type: "out_of_sample", outcome: "conditional", notes: "OOS validation conditional: signal weaker post-2022", rid: "res-003", delta: -0.03 },
    ]),
    confidenceHistory: confHistory(0.55, [
      { date: "2026-01-05", delta: 0.12, event: "Granger causality" }, { date: "2026-01-20", delta: 0.08, event: "Sector study" },
      { date: "2026-01-28", delta: -0.03, event: "Partial OOS" },
    ]),
    recommendations: recs([
      { type: "validate_additional_markets", title: "Validate on European Volatility Markets", rationale: "EURO STOXX vol surface may show similar skew-rotation lead. Broadens evidence base.", priority: "high", effort: "medium", impact: "Could establish as cross-market phenomenon" },
      { type: "increase_sample_size", title: "Extend to Individual Sector Vol Surfaces", rationale: "Using sector-specific IV skew may improve signal precision.", priority: "medium", effort: "high", impact: "Expected signal improvement of 15-20% in IC" },
    ]),
  },
  {
    title: "ADR Cointegration Breaks Under Market Stress",
    summary: "Statistical arbitrage on ADR pairs relies on cointegration that structurally breaks during crisis periods (VIX > 30). Johansen test shows failure rate increases from 13% to 69%. Strategies must incorporate stress filters.",
    status: "established", confidence: 0.89, researchProgramId: rp(6),
    supportingHypotheses: [hy(16), hy(17)], contradictingHypotheses: [],
    supportingEvidence: [ev(8), ev(26)], contradictingEvidence: [],
    relatedExperiments: [ex(7), ex(26)], relatedDatasets: [ds(1), ds(9)],
    tags: ["adr", "cointegration", "stress-filter", "stat-arb"], researcherId: "res-002",
    createdAt: "2026-01-25T10:00:00Z", updatedAt: "2026-01-30T10:00:00Z", citations: 8,
    validationHistory: valHistory([
      { date: "2026-01-28", type: "replication", outcome: "passed", notes: "Stress regime analysis replicated on 2020 COVID data", rid: "res-001", delta: 0.07 },
    ]),
    confidenceHistory: confHistory(0.60, [
      { date: "2025-12-01", delta: 0.12, event: "Johansen test" }, { date: "2026-01-10", delta: 0.10, event: "Stress analysis" },
      { date: "2026-01-28", delta: 0.07, event: "COVID replication" },
    ]),
    recommendations: recs([
      { type: "add_volatility_filter", title: "Implement Dynamic VIX Gate", rationale: "Current threshold is static at VIX=30. Dynamic VIX percentile gate may be more robust.", priority: "high", effort: "low", impact: "Reduce adverse selection by 30-40%" },
      { type: "validate_additional_markets", title: "Extend to Emerging Market ADRs", rationale: "EM ADRs may have different cointegration dynamics and wider stress thresholds.", priority: "medium", effort: "medium", impact: "Opportunity to expand universe and diversify alpha" },
    ]),
  },
  {
    title: "XGBoost Factor Timing Achieves Positive IC Across Factor Exposures",
    summary: "ML factor timing using XGBoost achieves mean IC of 0.06 across value, momentum, quality, and low-vol factor exposures. SHAP analysis reveals value (38%), momentum (29%), quality (18%), low-vol (15%) as dominant features.",
    status: "theory", confidence: 0.85, researchProgramId: rp(7),
    supportingHypotheses: [hy(19), hy(20)], contradictingHypotheses: [hy(21)],
    supportingEvidence: [ev(7), ev(27)], contradictingEvidence: [],
    relatedExperiments: [ex(8), ex(27)], relatedDatasets: [ds(4), ds(10)],
    tags: ["ml", "xgboost", "factor-timing", "shap"], researcherId: "res-003",
    createdAt: "2026-01-26T09:00:00Z", updatedAt: "2026-02-01T10:00:00Z", citations: 5,
    validationHistory: valHistory([
      { date: "2026-01-30", type: "out_of_sample", outcome: "conditional", notes: "OOS IC 0.04 vs IS IC 0.06; slight overfit detected", rid: "res-005", delta: -0.04 },
    ]),
    confidenceHistory: confHistory(0.60, [
      { date: "2026-01-05", delta: 0.15, event: "XGBoost training" }, { date: "2026-01-20", delta: 0.10, event: "SHAP analysis" },
      { date: "2026-01-30", delta: -0.04, event: "OOS detected overfit" }, { date: "2026-02-01", delta: 0.04, event: "Regularised model" },
    ]),
    recommendations: recs([
      { type: "increase_sample_size", title: "Add More Macro Features", rationale: "Current feature set lacks credit spread and currency features which may improve IC.", priority: "medium", effort: "medium", impact: "Expected IC improvement 0.01-0.02" },
      { type: "add_volatility_filter", title: "Add Regime-Specific Models", rationale: "Single model across regimes may underfit. Separate bull/bear models could improve IC.", priority: "high", effort: "high", impact: "Potential IC improvement 0.02-0.04" },
    ]),
  },
  {
    title: "Satellite Parking Data Shows Weak Preliminary Signal for REIT Earnings",
    summary: "Preliminary analysis of satellite-derived parking occupancy for US retail REITs shows directional correlation with quarterly earnings surprises in 61% of cases. Data quality and coverage gaps limit current confidence.",
    status: "hypothesis", confidence: 0.45, researchProgramId: rp(8),
    supportingHypotheses: [hy(22)], contradictingHypotheses: [],
    supportingEvidence: [], contradictingEvidence: [],
    relatedExperiments: [ex(4)], relatedDatasets: [ds(6)],
    tags: ["alt-data", "satellite", "reit", "earnings"], researcherId: "res-004",
    createdAt: "2026-01-28T17:00:00Z", updatedAt: "2026-01-28T17:00:00Z", citations: 0,
    validationHistory: [],
    confidenceHistory: confHistory(0.35, [{ date: "2026-01-28", delta: 0.10, event: "Preliminary correlation" }]),
    recommendations: recs([
      { type: "increase_sample_size", title: "Expand Satellite Coverage", rationale: "Current dataset covers 1,200 locations; need 5,000+ for statistical significance.", priority: "high", effort: "high", impact: "Could raise confidence to 0.65+ if signal holds at scale" },
      { type: "repeat_bearish_regime", title: "Test During Retail Sector Downturn", rationale: "Signal needs validation during retail sector stress (e.g., 2020 COVID lockdowns).", priority: "high", effort: "medium", impact: "Critical robustness check" },
    ]),
  },
  {
    title: "FX Bollinger Band Reversion Outperforms in Low-IV Regimes",
    summary: "FX mean-reversion via Bollinger Bands (20/2) with IV < 18 conditioning improves win rate from 52% to 63% on G10 pairs, while reducing drawdown by 18%. Trade frequency drops 40% but risk-adjusted returns improve substantially.",
    status: "established", confidence: 0.82, researchProgramId: rp(9),
    supportingHypotheses: [hy(25), hy(26)], contradictingHypotheses: [],
    supportingEvidence: [ev(3), ev(29)], contradictingEvidence: [],
    relatedExperiments: [ex(2), ex(29)], relatedDatasets: [ds(2)],
    tags: ["fx", "bollinger", "mean-reversion", "iv-conditioning"], researcherId: "res-002",
    createdAt: "2026-01-05T10:00:00Z", updatedAt: "2026-01-31T14:00:00Z", citations: 7,
    validationHistory: valHistory([
      { date: "2026-01-25", type: "replication", outcome: "passed", notes: "Replicated on EM FX with consistent improvement in low-IV regime", rid: "res-004", delta: 0.05 },
    ]),
    confidenceHistory: confHistory(0.55, [
      { date: "2025-12-15", delta: 0.12, event: "Bollinger study" }, { date: "2026-01-10", delta: 0.08, event: "IV conditioning" },
      { date: "2026-01-25", delta: 0.05, event: "EM replication" },
    ]),
    recommendations: recs([
      { type: "validate_additional_markets", title: "Validate on EM FX Pairs", rationale: "EM FX shows different vol characteristics; signal robustness in these markets is unknown.", priority: "medium", effort: "medium", impact: "Universe expansion opportunity" },
    ]),
  },
  {
    title: "Time-Series Momentum Exhibits Positive Sharpe Across All Major Asset Classes",
    summary: "12-month time-series momentum in equities, bonds, commodities, and currencies consistently produces Sharpe ratios of 0.4-0.7. Strategy suffers maximum losses during sharp reversals (momentum crashes) which correlate with bear market rebounds.",
    status: "established", confidence: 0.90, researchProgramId: rp(10),
    supportingHypotheses: [hy(28), hy(30)], contradictingHypotheses: [],
    supportingEvidence: [ev(30), ev(50)], contradictingEvidence: [],
    relatedExperiments: [ex(30), ex(50)], relatedDatasets: [ds(1), ds(2), ds(4)],
    tags: ["momentum", "tsmom", "cross-asset", "crash-risk"], researcherId: "res-005",
    createdAt: "2025-10-25T10:00:00Z", updatedAt: "2026-01-20T11:00:00Z", citations: 22,
    validationHistory: valHistory([
      { date: "2026-01-05", type: "replication", outcome: "passed", notes: "100+ year data confirms TSMOM robustness", rid: "res-001", delta: 0.05 },
      { date: "2026-01-15", type: "live_test", outcome: "passed", notes: "Live portfolio confirms positive carry", rid: "res-005", delta: 0.04 },
    ]),
    confidenceHistory: confHistory(0.65, [
      { date: "2025-11-01", delta: 0.10, event: "Cross-asset study" }, { date: "2025-12-01", delta: 0.08, event: "Crash analysis" },
      { date: "2026-01-05", delta: 0.05, event: "Historical replication" }, { date: "2026-01-15", delta: 0.04, event: "Live test" },
    ]),
    recommendations: recs([
      { type: "add_volatility_filter", title: "Implement Volatility Scaling", rationale: "Volatility-scaled TSMOM reduces crash risk while maintaining Sharpe. Standard extension.", priority: "high", effort: "low", impact: "Expected drawdown reduction 20-30%" },
    ]),
  },
];

// Generate remaining 70 knowledge entities deterministically
export const MOCK_KNOWLEDGE_ENTITIES: KnowledgeEntity[] = [
  ...BASE_KNOWLEDGE.map((k, i) => ({ ...k, id: kw(i + 1) })),
  ...Array.from({ length: 70 }, (_, i) => {
    const n = i + 11;
    const rpIdx = (n % 20) + 1;
    const status = (["hypothesis", "theory", "established", "refuted", "established", "theory", "established", "hypothesis"] as const)[i % 8]!;
    const confidence = +Math.max(0.25, Math.min(0.98, 0.50 + Math.sin(n * 1.7) * 0.30)).toFixed(2);
    const hyBase = Math.max(1, (n % 60) + 1);
    const evBase = Math.max(1, (n % 60) + 1);
    return {
      id: kw(n),
      title: [
        "Transaction Costs Materially Reduce Small-Cap Momentum Alpha",
        "Volatility Clustering Creates Predictable Risk Windows",
        "HMM Non-Stationarity Limits Long-Run Model Stability",
        "MD&A Sentiment Shows Marginal Long-Horizon Signal",
        "VIX Term Structure Has Limited Sector Timing Value",
        "ADR Convergence Speed is Regime-Dependent",
        "ML Factor Overfitting Requires Aggressive Regularisation",
        "Satellite Data Quality Remains a Significant Constraint",
        "FX Carry Exhibits Crash Risk Under Stress",
        "Momentum-Value Portfolio Delivers Superior Diversification",
        "Low-Volatility Anomaly Robust Across Developed Markets",
        "Quality Factor Earnings Premium Persists Globally",
        "Analyst Revision Momentum Predicts Surprise Direction",
        "Yield Curve Carry Dominates Bond Return Attribution",
        "Natural Gas Winter Seasonality Confirmed in 30-Year Data",
        "BTC Funding Rate Signal Needs More Evidence",
        "Market Impact Follows Empirical Square Root Law",
        "Factor Correlation Rises During Stress Periods",
        "Earnings Call Tone Has Next-Day Price Predictability",
        "PMI Surprises Drive Cross-Asset Rebalancing",
        "SMA Crossover Performance Superior for Large Spreads",
        "Realized Vol Forecasts Improve Signal Conditioning",
        "HMM 4-State Model Under Investigation",
        "Analyst Report Lead Time May Exceed 2 Days",
        "Put-Call Ratio Contrarian Signal Validated",
        "ADR Intraday Convergence Dynamics Unconfirmed",
        "XGBoost Regime-Specific Models Show Promise",
        "Satellite Cargo Signal Under Early Investigation",
        "FX Mean Reversion Validated on EM Pairs",
        "Momentum Crash Risk Mitigated by Vol Scaling",
        "Low-Vol Alpha Decay Post-2012 Inconclusive",
        "Earnings Quality Accruals Metric is Robust",
        "Insider Buying Signal Outperforms in Small-Cap",
        "Bond Butterfly Trades Show Mean-Reversion",
        "Commodity Momentum Lookback Sensitivity",
        "On-Chain HODL Wave Needs Further Analysis",
        "TWAP vs VWAP Study Confirms VWAP Superiority",
        "Tail Risk CVaR Outperforms VaR in Stress",
        "Q&A Aggressiveness Signal in Early Development",
        "Dollar Strength Adversely Affects EM Equities",
        "Liquidity Premium Time-Variation Confirmed",
        "Short Reversal Profits from Institutional Flow",
        "Sector Rotation Follows Business Cycle Phases",
        "Value Factor Requires 5+ Year Horizon",
        "Dividend Growth Predicts Long-Run Returns",
        "Share Buybacks Signal Management Confidence",
        "ESG Screening Compatible with Positive Alpha",
        "Earnings Yield Spread Predicts Equity Premium",
        "Momentum Profits Survive After Costs in Large-Cap",
        "Value-Momentum Combination Dominates Either Alone",
        "Market-Neutral Factors Reduce Macro Beta",
        "Currency Hedging Value-Additive Long-Term",
        "Commodity Term Structure Contains Carry Premium",
        "Cross-Sectional Dispersion Predicts Manager Alpha",
        "Smart Beta Strategies Face Capacity Limits",
        "Multi-Factor Models Reduce Idiosyncratic Risk",
        "Factor Crowding Increases Drawdown Risk",
        "Style Rotation Predictable by Macro Variables",
        "Return Seasonality Exists at Monthly Frequency",
        "Bond Risk Premium is Counter-Cyclical",
        "Credit Spreads Lead Bond Spread Widening",
        "Variance Risk Premium Positive on Average",
        "Skewness Preference Explains Lottery Stock Pricing",
        "Attention Proxies Predict Volume Spikes",
        "Index Inclusion Effect is Transient",
        "Short Interest is Contrarian Indicator",
        "Announcement Returns Dwarf Post-Event Drift",
        "Price-to-Book Has Weakened Post-2000",
        "Intangible Assets Undermine Traditional Value Metrics",
        "Factor Crowding Increases Correlation in Stress",
      ][i] ?? `Knowledge Entity ${n}`,
      summary: `Research finding ${n} from ${rp(rpIdx)} program. Confidence level ${Math.round(confidence * 100)}% based on accumulated evidence and validation history.`,
      status,
      confidence,
      researchProgramId: rp(rpIdx),
      supportingHypotheses: [hy(Math.max(1, hyBase))],
      contradictingHypotheses: i % 7 === 0 ? [hy(Math.max(1, (hyBase % 60) + 1))] : [],
      supportingEvidence: [ev(Math.max(1, evBase)), ev(Math.max(1, (evBase % 60) + 1))],
      contradictingEvidence: i % 9 === 0 ? [ev(Math.max(1, (evBase + 10) % 60 + 1))] : [],
      relatedExperiments: [ex(Math.min(60, n))],
      relatedDatasets: [ds(Math.min(17, (n % 17) + 1))],
      tags: ["factor", "systematic", "quantitative"],
      researcherId: ["res-001", "res-002", "res-003", "res-004", "res-005"][n % 5]!,
      createdAt: `2025-${String(Math.max(1, Math.min(12, (n % 12) + 1))).padStart(2, "0")}-15T09:00:00Z`,
      updatedAt: `2026-01-${String(Math.min(31, (n % 28) + 1)).padStart(2, "0")}T10:00:00Z`,
      citations: Math.max(0, Math.floor(Math.sin(n) * 10 + 5)),
      validationHistory: valHistory(
        i % 3 === 0 ? [{ date: "2026-01-15", type: "out_of_sample", outcome: "passed", notes: "OOS validation passed", rid: "res-001", delta: 0.05 }] : []
      ),
      confidenceHistory: confHistory(Math.max(0.2, confidence - 0.25), [
        { date: `2025-${String(Math.max(1, Math.min(12, (n % 12) + 1))).padStart(2, "0")}-01`, delta: 0.12, event: "Initial finding" },
        { date: "2026-01-15", delta: 0.08, event: "Validation" },
      ]),
      recommendations: recs([
        { type: "validate_additional_markets", title: "Validate on Additional Markets", rationale: "Broadening geographic scope increases confidence.", priority: "medium", effort: "medium", impact: "Expected confidence +0.05 if validated" },
      ]),
    } satisfies KnowledgeEntity;
  }),
];

// ── Evidence Links (200) – deterministic cross-links ────────────────────────

// First 60 are the core evidence, extend with 140 additional
export const ALL_EVIDENCE_IDS = Array.from({ length: 200 }, (_, i) => ev(i + 1));

// ── Knowledge Graph ──────────────────────────────────────────────────────────

const NODE_COLORS: Record<string, string> = {
  knowledge: "#6366f1",
  evidence: "#10b981",
  experiment: "#f59e0b",
  hypothesis: "#8b5cf6",
  dataset: "#06b6d4",
  research_program: "#f97316",
};

export function buildKnowledgeGraph(): KnowledgeGraph {
  const nodes: GraphNode[] = [];
  const edges: GraphEdge[] = [];
  let edgeId = 0;

  // ── Phase 1: Add ALL nodes first ────────────────────────────────────────

  // All 20 research program nodes
  MOCK_RESEARCH_PROGRAMS.forEach((rp, i) => {
    const angle = (i / MOCK_RESEARCH_PROGRAMS.length) * 2 * Math.PI;
    nodes.push({
      id: rp.id, type: "research_program",
      label: rp.name.split(" ").slice(0, 2).join(" "),
      status: rp.status, color: rp.color,
      x: 400 + Math.cos(angle) * 280, y: 320 + Math.sin(angle) * 220, radius: 22,
    });
  });

  // First 20 knowledge nodes (inner ring)
  MOCK_KNOWLEDGE_ENTITIES.slice(0, 20).forEach((k, i) => {
    const angle = (i / 20) * 2 * Math.PI;
    nodes.push({
      id: k.id, type: "knowledge",
      label: k.title.slice(0, 28) + "…",
      confidence: k.confidence, status: k.status, researchProgramId: k.researchProgramId,
      color: NODE_COLORS.knowledge,
      x: 400 + Math.cos(angle) * 170, y: 320 + Math.sin(angle) * 140, radius: 16,
    });
  });

  // First 15 hypothesis nodes (innermost ring)
  MOCK_KNOWLEDGE_HYPOTHESES.slice(0, 15).forEach((h, i) => {
    const angle = (i / 15) * 2 * Math.PI + 0.2;
    nodes.push({
      id: h.id, type: "hypothesis",
      label: h.title.slice(0, 24) + "…",
      confidence: h.confidence, status: h.status, researchProgramId: h.researchProgramId,
      color: NODE_COLORS.hypothesis,
      x: 400 + Math.cos(angle) * 90, y: 320 + Math.sin(angle) * 80, radius: 12,
    });
  });

  // ── Phase 2: Build edge set only after all nodes exist ──────────────────
  const nodeIdSet = new Set(nodes.map((n) => n.id));

  const addEdge = (source: string, target: string, type: GraphEdge["type"], weight = 0.7) => {
    if (nodeIdSet.has(source) && nodeIdSet.has(target)) {
      edges.push({ id: `e${edgeId++}`, source, target, type, weight });
    }
  };

  // Knowledge → research_program (derived_from)
  MOCK_KNOWLEDGE_ENTITIES.slice(0, 20).forEach((k) => {
    addEdge(k.id, k.researchProgramId, "derived_from", 0.8);
  });

  // Hypothesis → knowledge (supports)
  MOCK_KNOWLEDGE_HYPOTHESES.slice(0, 15).forEach((h) => {
    h.knowledgeIds.slice(0, 1).forEach((kId) => addEdge(h.id, kId, "supports", h.confidence));
  });

  // Supporting / contradicting edges
  MOCK_KNOWLEDGE_ENTITIES.slice(0, 10).forEach((k) => {
    k.contradictingHypotheses.forEach((hId) => addEdge(hId, k.id, "contradicts", 0.5));
    k.supportingHypotheses.slice(0, 1).forEach((hId) => addEdge(hId, k.id, "supports", 0.7));
  });

  return { nodes, edges };
}

export const MOCK_KNOWLEDGE_GRAPH = buildKnowledgeGraph();

// ── Contradictions ────────────────────────────────────────────────────────────

export const MOCK_CONTRADICTIONS: Contradiction[] = [
  {
    id: "CONT-001", title: "HMM Stationarity vs Non-Stationarity",
    type: "hypothesis", entityAId: hy(7), entityATitle: "3-State HMM Accurately Classifies Bull/Bear/Crisis Regimes",
    entityBId: hy(9), entityBTitle: "HMM Transition Probabilities Are Non-Stationary",
    description: "HYP-007 assumes stable HMM transition probabilities over the full backtest, while HYP-009 finds structural breaks around major macro events. This contradicts the stationarity assumption and limits out-of-sample reliability.",
    severity: "moderate", resolutionSuggestions: ["Use rolling-window HMM re-estimation", "Add structural break test to validation pipeline", "Consider regime-specific HMM models"],
    researchProgramIds: [rp(3)], status: "investigating", createdAt: "2026-01-20T10:00:00Z",
  },
  {
    id: "CONT-002", title: "NLP Short-Term vs Long-Term Predictability",
    type: "hypothesis", entityAId: hy(10), entityATitle: "FinBERT Sentiment from 10-Q Filings Has No Predictive Power",
    entityBId: hy(11), entityBTitle: "MD&A Sentiment Has Longer-Horizon Predictive Power",
    description: "KNW-004 establishes that 5-day horizon NLP sentiment is unpredictive, but HYP-011 hypothesises longer-horizon signal exists in MD&A. Currently unresolved as MD&A experiment is still in progress.",
    severity: "minor", resolutionSuggestions: ["Complete EXP-2026-024 MD&A analysis", "Test 30/60/90 day return horizons explicitly", "Separate 10-Q risk sections from MD&A analysis"],
    researchProgramIds: [rp(4)], status: "open", createdAt: "2026-01-10T10:00:00Z",
  },
  {
    id: "CONT-003", title: "IV Skew Signal Strength Post-2022",
    type: "evidence", entityAId: ev(6), entityATitle: "IV Skew Leads Sector Rotation by 3 Trading Days",
    entityBId: ev(25), entityBTitle: "Put/Call Ratio as Contrarian Indicator",
    description: "EVID-006 demonstrates robust Granger causality 2018-2022, but out-of-sample validation (2022-2025) shows significantly weaker signal. Structural change in options market microstructure may have eroded the lead-lag relationship.",
    severity: "major", resolutionSuggestions: ["Investigate 2022 market structure changes (0DTE options)", "Test sub-period stability of Granger causality", "Consider alternative skew measures (SKEW index)"],
    researchProgramIds: [rp(5)], status: "investigating", createdAt: "2026-01-28T10:00:00Z",
  },
  {
    id: "CONT-004", title: "ADR Convergence Speed During Market Hours",
    type: "hypothesis", entityAId: hy(17), entityATitle: "Cointegration Breaks Under Market Stress",
    entityBId: hy(18), entityBTitle: "ADR Spread Convergence Speed is Faster During US Market Hours",
    description: "HYP-017 demonstrates cointegration failure during stress periods, while HYP-018 suggests faster convergence during US market hours. The interaction between stress regimes and intraday timing is not yet understood.",
    severity: "minor", resolutionSuggestions: ["Analyse intraday convergence conditional on VIX level", "Decompose convergence by market overlap periods", "Test stress vs normal regime convergence speed separately"],
    researchProgramIds: [rp(6)], status: "open", createdAt: "2026-01-15T10:00:00Z",
  },
  {
    id: "CONT-005", title: "ML Factor Timing In-Sample vs OOS Performance",
    type: "validation", entityAId: kw(7), entityATitle: "XGBoost Factor Timing Achieves Positive IC",
    entityBId: kw(27), entityBTitle: "ML Factor Overfitting Requires Aggressive Regularisation",
    description: "In-sample IC of 0.06 drops to 0.04 OOS. While still positive, the gap indicates model complexity may be capturing noise. Regularisation reduces overfit but also limits in-sample IC to 0.05.",
    severity: "moderate", resolutionSuggestions: ["Apply elastic net regularisation", "Reduce feature space to top-10 SHAP features", "Use walk-forward cross-validation exclusively", "Consider simpler linear combination as benchmark"],
    researchProgramIds: [rp(7)], status: "investigating", createdAt: "2026-02-01T10:00:00Z",
  },
  {
    id: "CONT-006", title: "Low-Vol Anomaly Post-Publication Persistence",
    type: "hypothesis", entityAId: hy(31), entityATitle: "Low-Volatility Stocks Outperform on Risk-Adjusted Basis",
    entityBId: hy(32), entityBTitle: "Low-Vol Anomaly Weakens After Publication",
    description: "KNW-041 demonstrates robust low-vol premium pre-2012, but HYP-032 finds weakening post-publication alpha. The anomaly may be partially arbitraged away, reducing future expected returns.",
    severity: "moderate", resolutionSuggestions: ["Test alpha decay explicitly pre vs post 2012", "Compare low-vol factor in different regions", "Adjust for transaction costs in more granular periods"],
    researchProgramIds: [rp(11)], status: "investigating", createdAt: "2026-01-10T10:00:00Z",
  },
  {
    id: "CONT-007", title: "Momentum Persistence vs Momentum Crashes",
    type: "evidence", entityAId: kw(1), entityATitle: "Momentum Persistence in Mid-Cap Equities is Regime-Dependent",
    entityBId: kw(10), entityBTitle: "Time-Series Momentum Exhibits Positive Sharpe Across Asset Classes",
    description: "Both KNW-001 and KNW-010 show positive momentum Sharpe, but crash dynamics differ. Mid-cap momentum crashes are more severe and less predictable than cross-asset TSMOM crashes.",
    severity: "minor", resolutionSuggestions: ["Unify crash analysis framework across both programs", "Compare crash predictors across universes", "Develop common momentum crash hedge overlay"],
    researchProgramIds: [rp(1), rp(10)], status: "open", createdAt: "2026-01-20T10:00:00Z",
  },
  {
    id: "CONT-008", title: "Factor Timing IC vs Model Complexity",
    type: "validation", entityAId: kw(7), entityATitle: "XGBoost Factor Timing Achieves Positive IC",
    entityBId: kw(27), entityBTitle: "ML Factor Overfitting Requires Aggressive Regularisation",
    description: "Two knowledge entities within RP-007 simultaneously support factor timing ML and warn against overfitting. The optimal model complexity point remains unestablished.",
    severity: "moderate", resolutionSuggestions: ["Systematic model complexity sweep", "Define minimum viable IC threshold for deployment", "Mandatory walk-forward validation protocol"],
    researchProgramIds: [rp(7)], status: "open", createdAt: "2026-02-02T10:00:00Z",
  },
];

// ── Deterministic confidence trend data for charts ───────────────────────────

export const MOCK_CONFIDENCE_TRENDS = MOCK_KNOWLEDGE_ENTITIES.slice(0, 12).map(k => ({
  id: k.id,
  title: k.title.slice(0, 40) + "…",
  program: k.researchProgramId,
  currentConfidence: k.confidence,
  data: k.confidenceHistory,
}));

export const MOCK_KNOWLEDGE_GROWTH_EXPLORER = [
  { month: "2025-09", total: 3, established: 1, theory: 1, hypothesis: 1, refuted: 0 },
  { month: "2025-10", total: 8, established: 3, theory: 2, hypothesis: 3, refuted: 0 },
  { month: "2025-11", total: 15, established: 7, theory: 3, hypothesis: 4, refuted: 1 },
  { month: "2025-12", total: 28, established: 14, theory: 6, hypothesis: 6, refuted: 2 },
  { month: "2026-01", total: 55, established: 28, theory: 12, hypothesis: 12, refuted: 3 },
  { month: "2026-02", total: 80, established: 42, theory: 18, hypothesis: 16, refuted: 4 },
];

export const MOCK_EVIDENCE_CONTRIBUTION = Array.from({ length: 10 }, (_, i) => ({
  program: MOCK_RESEARCH_PROGRAMS[i]!.name.split(" ").slice(0, 2).join(" "),
  supporting: Math.floor(Math.abs(Math.sin(i * 2.1)) * 20) + 5,
  contradicting: Math.floor(Math.abs(Math.sin(i * 1.3)) * 5) + 1,
  total: Math.floor(Math.abs(Math.sin(i * 2.1)) * 20) + 6,
}));

export const MOCK_VALIDATION_OUTCOMES = [
  { month: "2025-10", passed: 3, failed: 0, conditional: 1 },
  { month: "2025-11", passed: 5, failed: 1, conditional: 2 },
  { month: "2025-12", passed: 8, failed: 2, conditional: 3 },
  { month: "2026-01", passed: 14, failed: 2, conditional: 5 },
  { month: "2026-02", passed: 18, failed: 3, conditional: 6 },
];

export const MOCK_PROGRAM_CONFIDENCE = MOCK_RESEARCH_PROGRAMS.map(rp => {
  const kws = MOCK_KNOWLEDGE_ENTITIES.filter(k => k.researchProgramId === rp.id);
  const avg = kws.length > 0 ? kws.reduce((s, k) => s + k.confidence, 0) / kws.length : 0;
  return { program: rp.name.split(" ").slice(0, 2).join(" "), confidence: +avg.toFixed(2), count: kws.length, color: rp.color };
});

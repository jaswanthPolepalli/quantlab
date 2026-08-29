/**
 * Evidence Explorer – Rich Mock Data
 * 100+ evidence records, 25 experiments, 15 hypotheses, 40 relationships, 12 datasets
 */

import type {
  RichEvidence,
  EvidenceRelationship,
  TimelineEvent,
} from "@/types/evidence";
import { RESEARCHERS } from "./researchers";

// ── Hypothesis Registry ───────────────────────────────────────────────────────

export const HYPOTHESES = [
  { id: "HYP-2026-001", title: "SMA Crossover Generates Persistent Alpha", program: "RP-001-SMA-Crossover" },
  { id: "HYP-2026-002", title: "Volatility Conditioning Improves Mean Reversion", program: "RP-002-MeanReversion" },
  { id: "HYP-2026-003", title: "IV Skew Leads Sector Rotation", program: "RP-003-OptionsSignals" },
  { id: "HYP-2026-004", title: "ADR Pairs Cointegration Holds Under Normal Conditions", program: "RP-004-StatArb" },
  { id: "HYP-2026-005", title: "HMM Regime Detection Improves Portfolio Construction", program: "RP-005-RegimeDetection" },
  { id: "HYP-2026-006", title: "NLP Sentiment from SEC Filings Predicts Returns", program: "RP-006-NLPAlpha" },
  { id: "HYP-2026-007", title: "IV Skew Correlates with Subsequent Sector Momentum", program: "RP-003-OptionsSignals" },
  { id: "HYP-2026-008", title: "ML Factor Timing Outperforms Static Factor Weights", program: "RP-007-MLFactors" },
  { id: "HYP-2026-009", title: "Satellite Data Predicts Retail REIT Earnings Surprises", program: "RP-008-AltData" },
  { id: "HYP-2026-010", title: "Momentum Persists Beyond 12 Months in EM Equities", program: "RP-009-EMMomentum" },
  { id: "HYP-2026-011", title: "Order Flow Imbalance Predicts Intraday Reversals", program: "RP-010-Microstructure" },
  { id: "HYP-2026-012", title: "Credit Spreads Lead Equity Drawdowns by 2–4 Weeks", program: "RP-011-CrossAsset" },
  { id: "HYP-2026-013", title: "Short Selling Activity Signals Fundamental Deterioration", program: "RP-012-ShortSelling" },
  { id: "HYP-2026-014", title: "ESG Score Changes Predict Factor Exposure Shifts", program: "RP-013-ESGSignals" },
  { id: "HYP-2026-015", title: "Earnings Call Tone Predicts Post-Announcement Drift", program: "RP-006-NLPAlpha" },
];

export const RESEARCH_PROGRAMS = [
  "RP-001-SMA-Crossover",
  "RP-002-MeanReversion",
  "RP-003-OptionsSignals",
  "RP-004-StatArb",
  "RP-005-RegimeDetection",
  "RP-006-NLPAlpha",
  "RP-007-MLFactors",
  "RP-008-AltData",
  "RP-009-EMMomentum",
  "RP-010-Microstructure",
  "RP-011-CrossAsset",
  "RP-012-ShortSelling",
  "RP-013-ESGSignals",
];

// ── Dataset Registry ──────────────────────────────────────────────────────────

export const DATASET_SUMMARIES = [
  { id: "DS-2026-001", name: "US Equities OHLCV – Daily", source: "Refinitiv Eikon", startDate: "1993-01-04", endDate: "2026-01-31", rowCount: 148_200_000 },
  { id: "DS-2026-002", name: "G10 FX Spot – 1-Minute Bars", source: "EBS/Reuters", startDate: "2010-01-01", endDate: "2026-01-31", rowCount: 512_000_000 },
  { id: "DS-2026-003", name: "SPX/VIX Options Surface", source: "CBOE LiveVol", startDate: "2005-01-01", endDate: "2026-01-31", rowCount: 24_500_000 },
  { id: "DS-2026-004", name: "FRED Macro Indicators", source: "Federal Reserve", startDate: "1960-01-01", endDate: "2026-01-31", rowCount: 1_200_000 },
  { id: "DS-2026-005", name: "US ETF Holdings – Daily", source: "ETF.com / Bloomberg", startDate: "2015-01-01", endDate: "2026-01-31", rowCount: 18_000_000 },
  { id: "DS-2026-006", name: "Satellite Retail Parking", source: "Orbital Insight", startDate: "2020-01-01", endDate: "2026-01-15", rowCount: 180_000 },
  { id: "DS-2026-007", name: "Russell 2000 Constituents", source: "FTSE Russell", startDate: "2000-06-01", endDate: "2026-01-31", rowCount: 8_400_000 },
  { id: "DS-2026-008", name: "EM Equity OHLCV – Daily", source: "Bloomberg", startDate: "2000-01-01", endDate: "2026-01-31", rowCount: 82_000_000 },
  { id: "DS-2026-009", name: "SEC EDGAR 10-Q Filings", source: "SEC EDGAR", startDate: "2000-01-01", endDate: "2026-01-31", rowCount: 420_000 },
  { id: "DS-2026-010", name: "Corporate Credit Spreads", source: "ICE BofA Indices", startDate: "2000-01-01", endDate: "2026-01-31", rowCount: 6_200_000 },
  { id: "DS-2026-011", name: "Short Interest – Bi-Weekly", source: "FINRA", startDate: "2003-01-01", endDate: "2026-01-31", rowCount: 2_800_000 },
  { id: "DS-2026-012", name: "Earnings Call Transcripts", source: "Refinitiv StreetEvents", startDate: "2005-01-01", endDate: "2026-01-31", rowCount: 280_000 },
];

// ── Experiment Summaries ──────────────────────────────────────────────────────

const EXPERIMENT_SUMMARIES = [
  { id: "EXP-2026-001", title: "SMA Crossover Alpha on Mid-Cap Equities", strategy: "SMA Crossover", universe: "Russell 2000", status: "completed" },
  { id: "EXP-2026-002", title: "Volatility-Adjusted Mean Reversion in FX", strategy: "Bollinger Band Reversion", universe: "G10 FX", status: "running" },
  { id: "EXP-2026-003", title: "Options IV Skew as Market-Timing Signal", strategy: "IV Skew Momentum", universe: "S&P 500 Sectors", status: "running" },
  { id: "EXP-2026-004", title: "Satellite Imagery for Retail Foot Traffic", strategy: "Alt-Data Signal", universe: "US Retail REITs", status: "draft" },
  { id: "EXP-2026-005", title: "Cross-Asset Correlation Regime Detection via HMM", strategy: "HMM Regime", universe: "Multi-Asset", status: "completed" },
  { id: "EXP-2026-006", title: "NLP Sentiment from SEC 10-Q Filings", strategy: "NLP Sentiment", universe: "S&P 500", status: "failed" },
  { id: "EXP-2026-007", title: "Statistical Arbitrage on ADR Pairs", strategy: "Pairs Cointegration", universe: "ADRs", status: "paused" },
  { id: "EXP-2026-008", title: "Machine Learning Factor Timing with XGBoost", strategy: "ML Factor Timing", universe: "MSCI World Factors", status: "running" },
  { id: "EXP-2026-009", title: "Momentum Factor in EM Equities – Long Horizon", strategy: "Cross-Sectional Momentum", universe: "MSCI EM", status: "completed" },
  { id: "EXP-2026-010", title: "Order Flow Imbalance – Intraday Reversal Signal", strategy: "Market Microstructure", universe: "S&P 500 Futures", status: "completed" },
  { id: "EXP-2026-011", title: "Credit Spread Lead-Lag Analysis vs Equity Drawdowns", strategy: "Cross-Asset Lead-Lag", universe: "IG/HY Credit vs SPX", status: "running" },
  { id: "EXP-2026-012", title: "Short Interest Signal – Fundamental Deterioration", strategy: "Short Interest Factor", universe: "Russell 3000", status: "completed" },
  { id: "EXP-2026-013", title: "ESG Score Change Factor Timing", strategy: "ESG Momentum", universe: "MSCI World ESG", status: "running" },
  { id: "EXP-2026-014", title: "Earnings Call Tone Classifier – Post-Announcement Drift", strategy: "NLP Tone Analysis", universe: "S&P 1500", status: "running" },
  { id: "EXP-2026-015", title: "SMA Parameter Sensitivity – Robustness Analysis", strategy: "SMA Crossover", universe: "Russell 2000", status: "completed" },
  { id: "EXP-2026-016", title: "Regime-Conditional FX Carry Strategy", strategy: "FX Carry + HMM", universe: "G10 FX Carry", status: "completed" },
  { id: "EXP-2026-017", title: "Volatility Risk Premium – Options Writing", strategy: "Vol Risk Premium", universe: "SPX Options", status: "running" },
  { id: "EXP-2026-018", title: "Systematic Trend Following on Commodities", strategy: "MACD Trend", universe: "Bloomberg Commodities", status: "completed" },
  { id: "EXP-2026-019", title: "Intraday Reversal After Gap Openings", strategy: "Gap Reversal", universe: "S&P 500 Stocks", status: "completed" },
  { id: "EXP-2026-020", title: "Quality Factor in Small-Cap Equities", strategy: "Quality Factor", universe: "Russell 2000", status: "completed" },
  { id: "EXP-2026-021", title: "Multi-Strategy Ensemble Allocation", strategy: "Ensemble", universe: "Multi-Strategy", status: "draft" },
  { id: "EXP-2026-022", title: "Earnings Revision Momentum", strategy: "Revision Momentum", universe: "S&P 500", status: "running" },
  { id: "EXP-2026-023", title: "Convertible Bond Arbitrage Opportunities", strategy: "CB Arb", universe: "US Convertibles", status: "draft" },
  { id: "EXP-2026-024", title: "Supply Chain Disruption Signal via News NLP", strategy: "NLP News", universe: "Industrials Sector", status: "failed" },
  { id: "EXP-2026-025", title: "Cross-Sectional Volatility as Risk Signal", strategy: "Dispersion Signal", universe: "MSCI World", status: "completed" },
];

// ── Helper functions ──────────────────────────────────────────────────────────

function makeChecksum(id: string): string {
  let hash = 0;
  for (let i = 0; i < id.length; i++) {
    hash = ((hash << 5) - hash) + id.charCodeAt(i);
    hash |= 0;
  }
  return Math.abs(hash).toString(16).padStart(8, "0").repeat(4).slice(0, 32);
}

function makeConfidenceHistory(
  finalConfidence: number,
  createdAt: string,
  pointCount: number
): import("@/types/evidence").ConfidencePoint[] {
  const points: import("@/types/evidence").ConfidencePoint[] = [];
  const start = new Date(createdAt);
  const events = ["Initial hypothesis", "First pass", "Peer review", "OOS validation", "Final assessment"];

  for (let i = 0; i < pointCount; i++) {
    const pct = i / (pointCount - 1);
    const date = new Date(start.getTime() + pct * 30 * 24 * 60 * 60 * 1000);
    const noise = (Math.random() - 0.5) * 0.08;
    const c = Math.min(1, Math.max(0.1, finalConfidence * pct + noise + 0.15));
    points.push({
      date: date.toISOString().split("T")[0]!,
      confidence: Math.round(c * 100) / 100,
      event: i === 0 ? events[0] : i === Math.floor(pointCount / 2) ? events[2] : undefined,
    });
  }
  // Ensure final point matches
  points[points.length - 1]!.confidence = finalConfidence;
  points[points.length - 1]!.event = "Final assessment";
  return points;
}

function makeVersions(
  id: string,
  versionCount: number,
  createdAt: string
): import("@/types/evidence").EvidenceVersion[] {
  const changeTypes: Array<import("@/types/evidence").EvidenceVersion["changeType"]> = [
    "created", "updated", "validated", "extended", "updated",
  ];
  const summaries = [
    "Initial evidence record created",
    "Methodology updated with bootstrap confidence intervals",
    "Peer review validation completed",
    "Extended with additional OOS period results",
    "Robustness checks added across sub-periods",
  ];
  const versions: import("@/types/evidence").EvidenceVersion[] = [];
  const researcher = RESEARCHERS[Math.abs(id.charCodeAt(5)) % RESEARCHERS.length]!;

  for (let v = 1; v <= versionCount; v++) {
    const date = new Date(new Date(createdAt).getTime() + (v - 1) * 7 * 24 * 60 * 60 * 1000);
    versions.push({
      version: v,
      createdAt: date.toISOString(),
      author: RESEARCHERS[(v - 1) % RESEARCHERS.length]!,
      changeType: changeTypes[(v - 1) % changeTypes.length]!,
      changeSummary: summaries[(v - 1) % summaries.length]!,
      confidenceDelta: v > 1 ? Math.round((Math.random() * 0.1 - 0.05) * 100) / 100 : undefined,
      checksum: makeChecksum(id + v),
    });
  }
  return versions;
}

// ── Master Evidence Records ───────────────────────────────────────────────────

const RAW: Omit<RichEvidence, "confidenceHistory" | "versions" | "checksum">[] = [
  {
    id: "EVID-2026-001",
    experimentId: "EXP-2026-001",
    hypothesisId: "HYP-2026-001",
    datasetId: "DS-2026-001",
    researchProgram: "RP-001-SMA-Crossover",
    title: "SMA 20/50 Positive Sharpe Confirmed in OOS Period",
    type: "statistical",
    summary: "Out-of-sample backtest (2023–2025) confirms Sharpe ratio of 1.42 with statistical significance p < 0.01. Signal degrades below 0.8 in high-volatility regimes.",
    methodology: "Walk-forward OOS validation over 24 months, Newey-West HAC standard errors, BH multiple testing correction applied across 12 variants.",
    findings: "Sharpe 1.42 OOS, alpha 4.1% net of TCA, 58% win rate. Statistically significant at 1% level. Regime conditional breakdown: Bull 1.81, Bear 0.94, Crisis 0.31.",
    limitations: "Results based on daily close prices; intraday execution may differ. Russell 2000 liquidity constraints limit capacity below $200M AUM.",
    confidence: 0.88,
    validationStatus: "passed",
    tags: ["oos", "sharpe", "significance", "momentum", "equities"],
    researcher: RESEARCHERS[0]!,
    reviewers: [RESEARCHERS[1]!, RESEARCHERS[4]!],
    version: 3,
    relatedIds: ["EVID-2026-002", "EVID-2026-015", "EVID-2026-016"],
    createdAt: "2026-01-28T17:00:00Z",
    updatedAt: "2026-01-31T14:00:00Z",
    publishedAt: "2026-02-01T09:00:00Z",
    metrics: { sharpe: 1.42, returns: 0.187, maxDrawdown: -0.082, winRate: 0.58, alpha: 0.041, beta: 0.72, pValue: 0.008, tStatistic: 3.24, sampleSize: 347, informationRatio: 0.91 },
    validation: { id: "VAL-2026-001", validatorId: "VAL-2026-001", status: "passed", score: 87, reviewer: RESEARCHERS[1]!, completedAt: "2026-01-31T16:00:00Z", findings: ["OOS period adequately sized", "BH correction applied"], recommendations: ["Add capacity analysis"] },
    datasetInfo: DATASET_SUMMARIES[0]!,
    experimentInfo: EXPERIMENT_SUMMARIES[0]!,
  },
  {
    id: "EVID-2026-002",
    experimentId: "EXP-2026-001",
    hypothesisId: "HYP-2026-001",
    datasetId: "DS-2026-001",
    researchProgram: "RP-001-SMA-Crossover",
    title: "Execution Slippage Reduces Alpha by 38 bps",
    type: "quantitative",
    summary: "Transaction cost analysis shows average slippage of 38 bps per trade on Russell 2000 names below $500M market cap, reducing gross alpha from 7.9% to 4.1% annualised.",
    methodology: "Implementation shortfall decomposition using VWAP benchmarks. Comparison across liquidity quintiles. 12-month TCA period Jan–Dec 2025.",
    findings: "Gross alpha 7.9% → net alpha 4.1%. Slippage variance: Q1 (large): 18 bps, Q5 (small): 61 bps. Timing cost dominates market impact at this frequency.",
    limitations: "TCA based on simulated orders, not live execution. Actual slippage may differ in stressed markets.",
    confidence: 0.95,
    validationStatus: "passed",
    tags: ["tca", "slippage", "alpha-decay", "transaction-costs"],
    researcher: RESEARCHERS[0]!,
    reviewers: [RESEARCHERS[1]!],
    version: 2,
    relatedIds: ["EVID-2026-001", "EVID-2026-020"],
    createdAt: "2026-01-29T09:30:00Z",
    updatedAt: "2026-01-30T11:00:00Z",
    publishedAt: "2026-02-01T09:00:00Z",
    metrics: { returns: -0.038, alpha: 0.041, sampleSize: 347 },
    validation: { id: "VAL-2026-001", validatorId: "VAL-2026-001", status: "passed", score: 87, reviewer: RESEARCHERS[1]!, completedAt: "2026-01-31T16:00:00Z", findings: ["TCA methodology sound"], recommendations: [] },
    datasetInfo: DATASET_SUMMARIES[0]!,
    experimentInfo: EXPERIMENT_SUMMARIES[0]!,
  },
  {
    id: "EVID-2026-003",
    experimentId: "EXP-2026-002",
    hypothesisId: "HYP-2026-002",
    datasetId: "DS-2026-002",
    researchProgram: "RP-002-MeanReversion",
    title: "IV Regime Conditioning Improves Win Rate by 11%",
    type: "quantitative",
    summary: "Filtering FX mean-reversion entries to low-IV periods (VIX < 18) improves win rate from 52% to 63%, though reduces trade frequency by 40%.",
    methodology: "Bollinger Band (2σ, 20d) entry signals filtered by rolling 20d realized vol regime. Regime defined as VIX percentile rank vs trailing 252-day history.",
    findings: "Unconditional win rate: 52%. Conditioned on VIX < 18th percentile: 63%. Risk-adjusted return improves from Sharpe 0.72 to 0.91. Capacity: $450M with minimal impact.",
    limitations: "Regime conditioning reduces trade count by 40%, increasing parameter estimation uncertainty. VIX as filter may introduce look-ahead on intraday signals.",
    confidence: 0.82,
    validationStatus: "in_review",
    tags: ["iv", "conditioning", "win-rate", "fx", "mean-reversion"],
    researcher: RESEARCHERS[1]!,
    reviewers: [RESEARCHERS[3]!],
    version: 2,
    relatedIds: ["EVID-2026-006", "EVID-2026-032"],
    createdAt: "2026-01-31T14:00:00Z",
    updatedAt: "2026-02-02T09:00:00Z",
    metrics: { sharpe: 0.91, returns: 0.104, maxDrawdown: -0.056, winRate: 0.63, sampleSize: 812 },
    validation: { id: "VAL-2026-004", validatorId: "VAL-2026-004", status: "in_review", reviewer: RESEARCHERS[3]!, findings: [], recommendations: [] },
    datasetInfo: DATASET_SUMMARIES[1]!,
    experimentInfo: EXPERIMENT_SUMMARIES[1]!,
  },
  {
    id: "EVID-2026-004",
    experimentId: "EXP-2026-005",
    hypothesisId: "HYP-2026-005",
    datasetId: "DS-2026-004",
    researchProgram: "RP-005-RegimeDetection",
    title: "HMM 3-State Regime Model Outperforms Benchmark",
    type: "computational",
    summary: "Three-state HMM (Bull / Bear / Crisis) classified regimes with 79% accuracy versus realized ex-post labels. Portfolio following regime signals achieved 22.4% CAGR vs 8.1% benchmark.",
    methodology: "Baum-Welch EM algorithm on 6 cross-asset features (equity vol, credit spread, yield curve slope, commodity trend, FX carry, dollar index). BIC model selection for state count.",
    findings: "3-state optimal (BIC=2847 vs 4-state BIC=2891). In-sample accuracy 84%, OOS 79%. Sharpe 1.87, CAGR 22.4% vs benchmark 8.1%. Crisis state detection lag: 3.2 days average.",
    limitations: "HMM assumes Gaussian emissions; fat tails in crisis may underweight stress transitions. Model trained on 2015-2025 — limited crisis observations.",
    confidence: 0.91,
    validationStatus: "passed",
    tags: ["hmm", "regime-classification", "cagr", "cross-asset", "macro"],
    researcher: RESEARCHERS[4]!,
    reviewers: [RESEARCHERS[0]!],
    version: 4,
    relatedIds: ["EVID-2026-027", "EVID-2026-033", "EVID-2026-050"],
    createdAt: "2026-01-16T10:00:00Z",
    updatedAt: "2026-01-20T15:00:00Z",
    publishedAt: "2026-01-21T09:00:00Z",
    metrics: { sharpe: 1.87, returns: 0.224, maxDrawdown: -0.048, winRate: 0.71, alpha: 0.068, beta: 0.31, informationRatio: 1.24, calmarRatio: 4.67, sampleSize: 52 },
    validation: { id: "VAL-2026-002", validatorId: "VAL-2026-002", status: "passed", score: 94, reviewer: RESEARCHERS[0]!, completedAt: "2026-01-20T14:00:00Z", findings: ["3-state justified via BIC", "Walk-forward correct", "OOS accuracy 79%"], recommendations: ["Consider 4-state for stagflation"] },
    datasetInfo: DATASET_SUMMARIES[3]!,
    experimentInfo: EXPERIMENT_SUMMARIES[4]!,
  },
  {
    id: "EVID-2026-005",
    experimentId: "EXP-2026-006",
    hypothesisId: "HYP-2026-006",
    datasetId: "DS-2026-009",
    researchProgram: "RP-006-NLPAlpha",
    title: "FinBERT Sentiment Signal Shows No Predictive Power",
    type: "statistical",
    summary: "Pearson correlation between 10-Q sentiment delta and 5-day forward returns: r = -0.04, p = 0.31. No economically or statistically significant relationship detected.",
    methodology: "FinBERT fine-tuned on 12,000 10-Q risk sections. Sentiment delta computed as current vs prior quarter. Forward return prediction at 1, 5, 10, 21-day horizons. Cross-sectional IC computed monthly.",
    findings: "IC mean: -0.02, ICIR: -0.18. No horizon shows significant alpha. Sector breakdown: 0 of 11 GICS sectors show p < 0.10. Negative result well-powered (n=28,400 filing-months).",
    limitations: "FinBERT base model; custom domain adaptation may yield different results. Risk factor section may not contain decision-relevant information vs MD&A.",
    confidence: 0.97,
    validationStatus: "passed",
    tags: ["nlp", "negative-result", "correlation", "finbert", "sentiment"],
    researcher: RESEARCHERS[0]!,
    reviewers: [RESEARCHERS[4]!],
    version: 2,
    relatedIds: ["EVID-2026-063", "EVID-2026-064"],
    createdAt: "2025-12-21T09:00:00Z",
    updatedAt: "2025-12-28T12:00:00Z",
    publishedAt: "2026-01-02T09:00:00Z",
    metrics: { pValue: 0.31, tStatistic: -0.04, sampleSize: 28400 },
    validation: { id: "VAL-2026-003", validatorId: "VAL-2026-003", status: "passed", score: 91, reviewer: RESEARCHERS[4]!, completedAt: "2025-12-28T11:00:00Z", findings: ["Null result properly established", "Robustness checks across sectors passed"], recommendations: ["Publish as negative result", "Try MD&A section"] },
    datasetInfo: DATASET_SUMMARIES[8]!,
    experimentInfo: EXPERIMENT_SUMMARIES[5]!,
  },
  {
    id: "EVID-2026-006",
    experimentId: "EXP-2026-003",
    hypothesisId: "HYP-2026-003",
    datasetId: "DS-2026-003",
    researchProgram: "RP-003-OptionsSignals",
    title: "IV Skew Leads Sector Rotation by 3 Trading Days",
    type: "observational",
    summary: "Granger causality tests show 25Δ RR on SPX leads sector rotation (XLF, XLE, XLK) by 3 trading days at 5% significance level across 2018–2025 data.",
    methodology: "Bivariate VAR(5) Granger causality test. IV skew defined as 25Δ put minus 25Δ call implied vol. Sector rotation measured as XLK-XLF return differential (rolling 5-day).",
    findings: "Optimal lag: 3 days (AIC). F-statistic: 4.81, p = 0.009. Causal strength: 12% variance explained. Breaks down during VIX > 25 regimes (p = 0.41 in high-vol periods).",
    limitations: "Granger causality ≠ economic causality. Lag selection sensitive to sample period. Vol surface data has gaps pre-2012.",
    confidence: 0.76,
    validationStatus: "in_review",
    tags: ["granger", "lead-lag", "sector-rotation", "options", "iv-skew"],
    researcher: RESEARCHERS[2]!,
    reviewers: [RESEARCHERS[4]!],
    version: 2,
    relatedIds: ["EVID-2026-007", "EVID-2026-028"],
    createdAt: "2026-01-30T11:00:00Z",
    updatedAt: "2026-02-02T10:00:00Z",
    metrics: { pValue: 0.009, tStatistic: 4.81, sampleSize: 1890 },
    validation: { id: "VAL-2026-005", validatorId: "VAL-2026-005", status: "in_review", reviewer: RESEARCHERS[4]!, findings: ["Tests correctly specified", "Lag selection needs justification"], recommendations: [] },
    datasetInfo: DATASET_SUMMARIES[2]!,
    experimentInfo: EXPERIMENT_SUMMARIES[2]!,
  },
  {
    id: "EVID-2026-007",
    experimentId: "EXP-2026-008",
    hypothesisId: "HYP-2026-008",
    datasetId: "DS-2026-005",
    researchProgram: "RP-007-MLFactors",
    title: "XGBoost Factor Timing: Value and Momentum Dominant Features",
    type: "computational",
    summary: "SHAP value analysis of XGBoost factor timing model: Value (38%), Momentum (29%), Quality (18%), Low-Vol (15%). ISM PMI and yield curve slope top macro features.",
    methodology: "TreeSHAP on 500-estimator XGBoost model. Feature set: 42 factor and macro inputs. Walk-forward expanding window from 2010. Monthly rebalancing.",
    findings: "Top 5 features: Value P/B (SHAP=0.38), 12-1 momentum (0.29), ROE quality (0.18), beta-adjusted vol (0.15), ISM PMI (0.11). Sharpe 1.31 OOS vs 0.87 equal-weight.",
    limitations: "Feature importance non-stationary across regimes. Model trained only on post-2008 era. Overfitting risk with 42 features despite L1 regularization.",
    confidence: 0.85,
    validationStatus: "pending",
    tags: ["shap", "feature-importance", "xgboost", "factor-timing", "ml"],
    researcher: RESEARCHERS[2]!,
    reviewers: [],
    version: 1,
    relatedIds: ["EVID-2026-004", "EVID-2026-058"],
    createdAt: "2026-02-01T10:00:00Z",
    updatedAt: "2026-02-01T10:00:00Z",
    metrics: { sharpe: 1.31, returns: 0.156, maxDrawdown: -0.063, alpha: 0.051, informationRatio: 0.88 },
    validation: { id: "VAL-2026-007", validatorId: "VAL-2026-007", status: "pending", reviewer: RESEARCHERS[1]!, findings: [], recommendations: [] },
    datasetInfo: DATASET_SUMMARIES[4]!,
    experimentInfo: EXPERIMENT_SUMMARIES[7]!,
  },
  {
    id: "EVID-2026-008",
    experimentId: "EXP-2026-007",
    hypothesisId: "HYP-2026-004",
    datasetId: "DS-2026-001",
    researchProgram: "RP-004-StatArb",
    title: "ADR Pairs: Cointegration Breaks During Market Stress",
    type: "statistical",
    summary: "Johansen cointegration test shows 87% of ADR pairs pass at 5% level under normal conditions, dropping to 31% during VIX > 30 periods. Strategy should incorporate stress filters.",
    methodology: "Johansen trace test on 180 ADR pairs. Rolling 252-day windows with 63-day step. Stress defined as VIX > 30 for ≥ 10 consecutive days. Coverage: 2014–2025.",
    findings: "Normal: 87% cointegrated (5%). Stress: 31%. Mean-reversion half-life inflates from 4.2 to 18.9 days during stress. Stop-loss trigger essential above VIX 28.",
    limitations: "Cointegration assumes linear relationship; structural breaks may not be detectable in real-time. Transaction costs not modeled in stress scenarios.",
    confidence: 0.89,
    validationStatus: "conditionally_passed",
    tags: ["cointegration", "stress", "adr", "pairs-trading", "stat-arb"],
    researcher: RESEARCHERS[1]!,
    reviewers: [RESEARCHERS[0]!],
    version: 2,
    relatedIds: ["EVID-2026-009", "EVID-2026-040"],
    createdAt: "2026-01-30T09:00:00Z",
    updatedAt: "2026-02-01T10:00:00Z",
    metrics: { sharpe: 0.74, returns: 0.087, maxDrawdown: -0.039, winRate: 0.55, sampleSize: 2381 },
    validation: { id: "VAL-2026-006", validatorId: "VAL-2026-006", status: "conditionally_passed", score: 74, reviewer: RESEARCHERS[0]!, completedAt: "2026-02-01T09:00:00Z", findings: ["Cointegration tests correct", "Stress analysis adequate"], recommendations: ["Must implement VIX > 30 suspension rule"] },
    datasetInfo: DATASET_SUMMARIES[0]!,
    experimentInfo: EXPERIMENT_SUMMARIES[6]!,
  },
  {
    id: "EVID-2026-009",
    experimentId: "EXP-2026-007",
    hypothesisId: "HYP-2026-004",
    datasetId: "DS-2026-001",
    researchProgram: "RP-004-StatArb",
    title: "ADR Half-Life Distribution: 2–8 Day Mean Reversion Window",
    type: "statistical",
    summary: "Ornstein-Uhlenbeck fitting to 180 ADR pair spreads reveals mean reversion half-life distribution: median 4.2 days, IQR 2.1–8.3 days. Optimal holding period 3–7 days.",
    methodology: "OU process fitted via OLS on spread changes. Half-life = ln(2)/κ. Distribution analysed across liquidity quintiles, sector groups, and geographic origin.",
    findings: "Median HL: 4.2d, mean: 5.8d (positive skew from outliers). Large-cap ADRs: 3.1d. Small-cap: 7.4d. Seasonal variation: Q4 HL extends by 1.8d (holiday liquidity reduction).",
    limitations: "OU assumption may not hold for structurally broken pairs. Half-life estimation error increases for fast-reverting pairs (HL < 2d).",
    confidence: 0.84,
    validationStatus: "passed",
    tags: ["ornstein-uhlenbeck", "half-life", "adr", "pairs-trading"],
    researcher: RESEARCHERS[1]!,
    reviewers: [RESEARCHERS[0]!],
    version: 2,
    relatedIds: ["EVID-2026-008"],
    createdAt: "2026-01-28T14:00:00Z",
    updatedAt: "2026-01-31T09:00:00Z",
    publishedAt: "2026-02-01T09:00:00Z",
    metrics: { sampleSize: 180 },
    validation: { id: "VAL-2026-006", validatorId: "VAL-2026-006", status: "conditionally_passed", score: 74, reviewer: RESEARCHERS[0]!, completedAt: "2026-02-01T09:00:00Z", findings: [], recommendations: [] },
    datasetInfo: DATASET_SUMMARIES[0]!,
    experimentInfo: EXPERIMENT_SUMMARIES[6]!,
  },
  {
    id: "EVID-2026-010",
    experimentId: "EXP-2026-009",
    hypothesisId: "HYP-2026-010",
    datasetId: "DS-2026-008",
    researchProgram: "RP-009-EMMomentum",
    title: "12-Month Momentum in EM Equities Generates Significant Alpha",
    type: "statistical",
    summary: "Cross-sectional momentum (12-1 month return) factor in MSCI EM generates IC of 0.052, t-stat 4.7, after double-sorting on size and liquidity screens.",
    methodology: "Fama-MacBeth regressions on MSCI EM universe (800+ constituents). Monthly rebalancing. Double-sort controls: size (small-cap vs large) and liquidity (ADV > $5M).",
    findings: "IC=0.052 (t=4.7), ICIR=0.71. Value-added vs equal-weight: +380 bps/year. Stronger in Asia ex-Japan (IC=0.068) vs Latin America (IC=0.031). January reversal documented.",
    limitations: "EM data quality and corporate actions may introduce noise. Currency effects not isolated. Capacity constraints severe in frontier markets.",
    confidence: 0.83,
    validationStatus: "passed",
    tags: ["momentum", "emerging-markets", "cross-sectional", "factor"],
    researcher: RESEARCHERS[3]!,
    reviewers: [RESEARCHERS[0]!],
    version: 3,
    relatedIds: ["EVID-2026-011", "EVID-2026-001"],
    createdAt: "2025-11-15T10:00:00Z",
    updatedAt: "2025-12-20T14:00:00Z",
    publishedAt: "2026-01-05T09:00:00Z",
    metrics: { informationRatio: 0.71, alpha: 0.038, pValue: 0.001, tStatistic: 4.7, sampleSize: 9600 },
    validation: { id: "VAL-2026-008", validatorId: "VAL-2026-008", status: "passed", score: 89, reviewer: RESEARCHERS[0]!, completedAt: "2025-12-18T14:00:00Z", findings: ["Fama-MacBeth correct", "Double-sort appropriate"], recommendations: [] },
    datasetInfo: DATASET_SUMMARIES[7]!,
    experimentInfo: EXPERIMENT_SUMMARIES[8]!,
  },
  {
    id: "EVID-2026-011",
    experimentId: "EXP-2026-009",
    hypothesisId: "HYP-2026-010",
    datasetId: "DS-2026-008",
    researchProgram: "RP-009-EMMomentum",
    title: "January Reversal Effect Eliminates EM Momentum in Q1",
    type: "observational",
    summary: "December winners experience -2.8% January reversal in EM equities, absorbing 30% of annual momentum alpha. Skip-January implementation recovers 80% of lost alpha.",
    methodology: "Monthly decomposition of IC across calendar months. Skip-January variant excludes December rebalancing. Tested against tax-loss harvesting and window-dressing hypotheses.",
    findings: "January IC: -0.031 (reversal). Feb–Nov mean IC: +0.067. Annual drag from January: 280 bps. Skip-January IC annualized: +0.058 (+60 bps vs base). Institutional ownership modulates effect.",
    limitations: "Tax-loss harvesting effect specific to US-listed EM names. Causal mechanism not established across all EM markets.",
    confidence: 0.79,
    validationStatus: "passed",
    tags: ["january-effect", "seasonality", "emerging-markets", "momentum"],
    researcher: RESEARCHERS[3]!,
    reviewers: [RESEARCHERS[0]!],
    version: 2,
    relatedIds: ["EVID-2026-010"],
    createdAt: "2025-12-01T10:00:00Z",
    updatedAt: "2025-12-20T14:00:00Z",
    publishedAt: "2026-01-05T09:00:00Z",
    metrics: { pValue: 0.04, tStatistic: -2.1, sampleSize: 9600 },
    validation: { id: "VAL-2026-008", validatorId: "VAL-2026-008", status: "passed", score: 89, reviewer: RESEARCHERS[0]!, completedAt: "2025-12-18T14:00:00Z", findings: [], recommendations: [] },
    datasetInfo: DATASET_SUMMARIES[7]!,
    experimentInfo: EXPERIMENT_SUMMARIES[8]!,
  },
];

// ── Generate remaining 90+ evidence records ───────────────────────────────────

const ADDITIONAL_TEMPLATES: Array<{
  suffix: number;
  expId: string;
  hypId: string;
  dsId: string;
  program: string;
  title: string;
  type: RichEvidence["type"];
  summary: string;
  confidence: number;
  validationStatus: RichEvidence["validationStatus"];
  tags: string[];
  researcherIdx: number;
  sharpe?: number;
  returns?: number;
  maxDrawdown?: number;
  winRate?: number;
  pValue?: number;
  sampleSize?: number;
}> = [
  { suffix: 12, expId: "EXP-2026-010", hypId: "HYP-2026-011", dsId: "DS-2026-001", program: "RP-010-Microstructure", title: "Order Flow Imbalance Predicts 5-Min Returns with IC=0.09", type: "computational", summary: "Order flow imbalance (OFI) based on best-bid/ask queue imbalance shows IC of 0.09 for 5-minute forward returns in S&P 500 futures. Signal decays entirely within 30 minutes.", confidence: 0.88, validationStatus: "passed", tags: ["microstructure", "order-flow", "intraday", "futures"], researcherIdx: 2, sharpe: 2.1, returns: 0.31, maxDrawdown: -0.021, winRate: 0.61, pValue: 0.001, sampleSize: 125000 },
  { suffix: 13, expId: "EXP-2026-010", hypId: "HYP-2026-011", dsId: "DS-2026-001", program: "RP-010-Microstructure", title: "Adverse Selection Cost Varies by Market-Cap Quintile", type: "quantitative", summary: "Adverse selection component of bid-ask spread (Kyle lambda) varies from 18% (large-cap) to 64% (micro-cap). OFI signal loses 80% of IC in bottom market-cap quintile.", confidence: 0.82, validationStatus: "passed", tags: ["adverse-selection", "kyle-lambda", "microstructure", "liquidity"], researcherIdx: 2, pValue: 0.003, sampleSize: 45000 },
  { suffix: 14, expId: "EXP-2026-011", hypId: "HYP-2026-012", dsId: "DS-2026-010", program: "RP-011-CrossAsset", title: "HY Credit Spreads Lead S&P 500 Drawdowns by 18 Days (Median)", type: "observational", summary: "Granger causality and event study confirm HY credit spread widening > 80 bps precedes equity drawdown > 5% by median 18 trading days across 12 stress episodes since 2000.", confidence: 0.87, validationStatus: "in_review", tags: ["credit-spreads", "lead-lag", "drawdown", "cross-asset"], researcherIdx: 4, pValue: 0.012, sampleSize: 6200 },
  { suffix: 15, expId: "EXP-2026-001", hypId: "HYP-2026-001", dsId: "DS-2026-007", program: "RP-001-SMA-Crossover", title: "SMA Signal Robust to Parameter Variation (10–30 / 40–60 Window)", type: "statistical", summary: "Sensitivity analysis over 36 SMA parameter combinations shows signal positive Sharpe in 31/36 cases. Core finding insensitive to ±5 day variation around 20/50 baseline.", confidence: 0.91, validationStatus: "passed", tags: ["robustness", "parameter-sensitivity", "sma", "momentum"], researcherIdx: 0, sharpe: 1.42, returns: 0.187, sampleSize: 36 },
  { suffix: 16, expId: "EXP-2026-015", hypId: "HYP-2026-001", dsId: "DS-2026-007", program: "RP-001-SMA-Crossover", title: "SMA Alpha Concentrated in Post-FOMC 3-Day Windows", type: "observational", summary: "34% of SMA alpha occurs in the 3 trading days following FOMC announcements (8 events/year). Excluding these windows reduces Sharpe from 1.42 to 0.91.", confidence: 0.78, validationStatus: "passed", tags: ["fomc", "event-study", "alpha-attribution", "sma"], researcherIdx: 0, sharpe: 0.91, pValue: 0.022, sampleSize: 80 },
  { suffix: 17, expId: "EXP-2026-016", hypId: "HYP-2026-005", dsId: "DS-2026-002", program: "RP-005-RegimeDetection", title: "Regime-Conditional FX Carry Eliminates Crisis Drawdowns", type: "quantitative", summary: "HMM regime filter applied to G10 FX carry reduces maximum drawdown from -18.4% to -7.2% while preserving 85% of carry returns. Crisis regime exits confirmed within 2.1 days.", confidence: 0.86, validationStatus: "passed", tags: ["fx-carry", "regime-filter", "drawdown", "hmm"], researcherIdx: 4, sharpe: 1.54, returns: 0.142, maxDrawdown: -0.072, winRate: 0.64 },
  { suffix: 18, expId: "EXP-2026-017", hypId: "HYP-2026-003", dsId: "DS-2026-003", program: "RP-003-OptionsSignals", title: "Variance Risk Premium Consistently Positive: 420 bps/year Average", type: "statistical", summary: "Implied-minus-realized variance risk premium on SPX averages 420 bps/year (t=8.2) from 2005–2025. Compressed but positive even post-2020. VRP selling Sharpe: 1.68.", confidence: 0.93, validationStatus: "passed", tags: ["vrp", "variance-risk-premium", "options", "spx"], researcherIdx: 2, sharpe: 1.68, returns: 0.124, maxDrawdown: -0.089, pValue: 0.0001, sampleSize: 5040 },
  { suffix: 19, expId: "EXP-2026-018", hypId: "HYP-2026-001", dsId: "DS-2026-001", program: "RP-001-SMA-Crossover", title: "Trend Following on Commodities: MACD(12,26,9) Sharpe 1.21 OOS", type: "statistical", summary: "MACD trend-following across 24 commodity futures achieves OOS Sharpe 1.21 over 2018–2025. Energy and metals lead; agricultural contracts contribute negatively.", confidence: 0.81, validationStatus: "passed", tags: ["trend-following", "commodities", "macd", "futures"], researcherIdx: 3, sharpe: 1.21, returns: 0.134, maxDrawdown: -0.097, winRate: 0.52, sampleSize: 2016 },
  { suffix: 20, expId: "EXP-2026-019", hypId: "HYP-2026-011", dsId: "DS-2026-001", program: "RP-010-Microstructure", title: "Gap-Open Reversal Signal: 67% Win Rate on SPY Opens > 0.5%", type: "statistical", summary: "S&P 500 stocks opening > 0.5% exhibit mean-reversion within first 30 minutes with 67% win rate. Effect strongest on low-IV days and in earnings-free periods.", confidence: 0.80, validationStatus: "passed", tags: ["gap-reversal", "intraday", "mean-reversion", "opening"], researcherIdx: 2, sharpe: 1.44, returns: 0.098, maxDrawdown: -0.031, winRate: 0.67, sampleSize: 3840 },
  { suffix: 21, expId: "EXP-2026-020", hypId: "HYP-2026-001", dsId: "DS-2026-007", program: "RP-001-SMA-Crossover", title: "Quality Factor Outperforms Value in Small-Cap Equities", type: "quantitative", summary: "High-quality (ROE + accruals + leverage composite) factor generates IC 0.071 vs Value IC 0.042 in Russell 2000. Quality factor more persistent beyond 3-month horizon.", confidence: 0.85, validationStatus: "passed", tags: ["quality-factor", "small-cap", "russell2000", "factor"], researcherIdx: 0, informationRatio: 0.88, alpha: 0.042, pValue: 0.005, sampleSize: 7200 },
  { suffix: 22, expId: "EXP-2026-012", hypId: "HYP-2026-013", dsId: "DS-2026-011", program: "RP-012-ShortSelling", title: "Short Interest Spike > 20% Signals Fundamental Deterioration", type: "observational", summary: "Bi-weekly short interest increases > 20% in 4-week windows precede negative earnings surprise by 2+ quarters in 71% of cases. Largest effect in cyclical sectors.", confidence: 0.82, validationStatus: "passed", tags: ["short-interest", "earnings-surprise", "fundamental", "signal"], researcherIdx: 1, pValue: 0.008, sampleSize: 4200 },
  { suffix: 23, expId: "EXP-2026-012", hypId: "HYP-2026-013", dsId: "DS-2026-011", program: "RP-012-ShortSelling", title: "Days-to-Cover Ratio Superior Short-Selling Metric vs Raw Interest", type: "quantitative", summary: "Days-to-cover (short interest / ADV) achieves IC 0.048 vs raw short interest ratio IC 0.029. Liquidity normalization critical for signal comparability across market caps.", confidence: 0.77, validationStatus: "passed", tags: ["days-to-cover", "short-interest", "liquidity-adjustment", "factor"], researcherIdx: 1, pValue: 0.021, sampleSize: 4200 },
  { suffix: 24, expId: "EXP-2026-013", hypId: "HYP-2026-014", dsId: "DS-2026-005", program: "RP-013-ESGSignals", title: "ESG Score Improvement Predicts Factor Exposure Rotation Toward Quality", type: "observational", summary: "Companies with sustained 2+ year ESG score improvement show systematic tilt toward quality and low-vol factor exposures. Factor alpha embedded: 180 bps/year in MSCI World.", confidence: 0.73, validationStatus: "in_review", tags: ["esg", "factor-rotation", "quality", "sustainability"], researcherIdx: 3, pValue: 0.041, sampleSize: 3600 },
  { suffix: 25, expId: "EXP-2026-014", hypId: "HYP-2026-015", dsId: "DS-2026-012", program: "RP-006-NLPAlpha", title: "Earnings Call Uncertainty Phrases Predict Post-Announcement Drift", type: "computational", summary: "BERT-extracted uncertainty phrase count from earnings calls (Loughran-McDonald dictionary) correlates with post-announcement drift magnitude: r=0.31, p<0.001 across 8,400 calls.", confidence: 0.79, validationStatus: "in_review", tags: ["earnings-call", "uncertainty", "nlp", "pad"], researcherIdx: 0, pValue: 0.001, tStatistic: 3.81, sampleSize: 8400 },
  { suffix: 26, expId: "EXP-2026-014", hypId: "HYP-2026-015", dsId: "DS-2026-012", program: "RP-006-NLPAlpha", title: "CEO vs CFO Speech Patterns Diverge Before Earnings Misses", type: "observational", summary: "Divergence between CEO and CFO linguistic certainty scores in same earnings call increases from baseline in 68% of subsequent earnings misses > 2 standard deviations.", confidence: 0.71, validationStatus: "pending", tags: ["earnings-call", "nlp", "ceo-cfo", "anomaly"], researcherIdx: 0, pValue: 0.028, sampleSize: 2100 },
  { suffix: 27, expId: "EXP-2026-005", hypId: "HYP-2026-005", dsId: "DS-2026-004", program: "RP-005-RegimeDetection", title: "HMM Bull-to-Bear Transition Confirmed by 4 Asset Class Signals", type: "computational", summary: "When HMM transitions from Bull→Bear state, 4 asset class signals align: credit spreads widen, yield curve flattens, commodity prices fall, equity vol spikes. All 4 confirmed in 2020, 2022 drawdowns.", confidence: 0.92, validationStatus: "passed", tags: ["hmm", "regime-transition", "multi-asset", "confirmation"], researcherIdx: 4, sampleSize: 12 },
  { suffix: 28, expId: "EXP-2026-003", hypId: "HYP-2026-007", dsId: "DS-2026-003", program: "RP-003-OptionsSignals", title: "25Δ Put Skew Spike Predicts Next-Month Sector Drawdown", type: "statistical", summary: "SPX 25Δ put skew spikes > 2σ above 20-day average predict next-calendar-month drawdown > 3% in XLF and XLE with 78% accuracy across 2010–2025.", confidence: 0.74, validationStatus: "in_review", tags: ["put-skew", "sector-drawdown", "options", "timing"], researcherIdx: 2, pValue: 0.018, sampleSize: 2400 },
  { suffix: 29, expId: "EXP-2026-022", hypId: "HYP-2026-008", dsId: "DS-2026-001", program: "RP-007-MLFactors", title: "Earnings Revision Momentum IC Highest Among Classic Factors", type: "statistical", summary: "3-month earnings revision momentum achieves IC=0.063 in S&P 500, ranking first among 8 factor candidates. More persistent beyond 6 months than price momentum (IC=0.048).", confidence: 0.86, validationStatus: "in_review", tags: ["earnings-revision", "momentum", "factor-comparison", "ic"], researcherIdx: 2, pValue: 0.003, sampleSize: 12600 },
  { suffix: 30, expId: "EXP-2026-025", hypId: "HYP-2026-005", dsId: "DS-2026-001", program: "RP-005-RegimeDetection", title: "Cross-Sectional Volatility Spike Precedes Regime Change by 5 Days", type: "observational", summary: "Cross-sectional volatility (dispersion) of S&P 500 1-day returns spikes > 1.5× 60-day average 5 days before HMM regime changes in 81% of transitions (n=32).", confidence: 0.77, validationStatus: "passed", tags: ["dispersion", "cross-sectional-vol", "regime-change", "leading-indicator"], researcherIdx: 4, pValue: 0.009, sampleSize: 32 },
  { suffix: 31, expId: "EXP-2026-002", hypId: "HYP-2026-002", dsId: "DS-2026-002", program: "RP-002-MeanReversion", title: "Bollinger Band Width Predicts FX Breakout vs Reversion", type: "quantitative", summary: "Narrow BB width (< 25th percentile 60d) predicts mean-reversion with 68% accuracy; wide BB width (> 75th percentile) predicts breakout with 61% accuracy. Signal combined with RSI improves to 72%/67%.", confidence: 0.80, validationStatus: "in_review", tags: ["bollinger-band", "breakout", "mean-reversion", "fx"], researcherIdx: 1, pValue: 0.014, sampleSize: 4800 },
  { suffix: 32, expId: "EXP-2026-002", hypId: "HYP-2026-002", dsId: "DS-2026-002", program: "RP-002-MeanReversion", title: "G10 FX Mean Reversion Alpha Declines Post-2020 in EURUSD", type: "observational", summary: "Sub-period analysis reveals EURUSD Bollinger reversion alpha declined from IC=0.041 (2010–2019) to IC=0.011 (2020–2025), coinciding with ECB QE and post-COVID structural shifts.", confidence: 0.83, validationStatus: "passed", tags: ["eurusd", "alpha-decay", "sub-period", "structural-break"], researcherIdx: 1, pValue: 0.031, sampleSize: 6000 },
  { suffix: 33, expId: "EXP-2026-005", hypId: "HYP-2026-005", dsId: "DS-2026-004", program: "RP-005-RegimeDetection", title: "4-State HMM Captures Stagflation Regime – Preliminary Evidence", type: "computational", summary: "Experimental 4-state HMM adds stagflation state (high inflation + negative growth). Identified in 1970s analog and 2022 period. OOS accuracy 74% vs 79% for 3-state — tradeoff documented.", confidence: 0.68, validationStatus: "pending", tags: ["hmm", "stagflation", "4-state", "experimental"], researcherIdx: 4, pValue: 0.08, sampleSize: 2400 },
  { suffix: 34, expId: "EXP-2026-011", hypId: "HYP-2026-012", dsId: "DS-2026-010", program: "RP-011-CrossAsset", title: "IG vs HY Spread Ratio Provides Cleaner Equity Risk Signal", type: "quantitative", summary: "IG/HY spread ratio (CDX.IG / CDX.HY) exhibits lower noise and 20% higher Granger F-statistic for predicting equity drawdowns vs absolute spread levels. Signal lag: 12 days optimal.", confidence: 0.81, validationStatus: "in_review", tags: ["ig-hy-ratio", "credit", "cross-asset", "signal-construction"], researcherIdx: 4, pValue: 0.019, sampleSize: 5800 },
  { suffix: 35, expId: "EXP-2026-013", hypId: "HYP-2026-014", dsId: "DS-2026-005", program: "RP-013-ESGSignals", title: "ESG Signal Has Negligible Alpha Net of Quality Factor Exposure", type: "statistical", summary: "Fama-MacBeth regression controlling for Quality factor shows ESG improvement alpha reduces from 180 bps to 40 bps (t=1.2, p=0.24). ESG signal largely subsumes Quality factor exposure.", confidence: 0.84, validationStatus: "in_review", tags: ["esg", "quality-factor", "alpha-decomposition", "negative-result"], researcherIdx: 3, pValue: 0.24, tStatistic: 1.2, sampleSize: 3600 },
  { suffix: 36, expId: "EXP-2026-023", hypId: "HYP-2026-004", dsId: "DS-2026-001", program: "RP-004-StatArb", title: "Convertible Bond Richness vs Parity: Mean-Reversion Opportunity", type: "quantitative", summary: "Convertible bond theoretical value (Black-Scholes parity) vs market price spread reverts with half-life 8.4 days. Signal IC=0.039 for 5-day returns on 280 US convertibles 2015–2025.", confidence: 0.72, validationStatus: "pending", tags: ["convertible-bond", "arb", "mean-reversion", "fixed-income"], researcherIdx: 1, pValue: 0.041, sampleSize: 14400 },
  { suffix: 37, expId: "EXP-2026-024", hypId: "HYP-2026-006", dsId: "DS-2026-009", program: "RP-006-NLPAlpha", title: "Supply Chain NLP News Signal: No Significant Alpha in Industrials", type: "statistical", summary: "BERT classifier identifying supply chain disruption news in Reuters/Bloomberg achieves AUC=0.71 but Industrials sector stock alpha IC=0.008 (p=0.44). Macro noise dominates stock-level signal.", confidence: 0.89, validationStatus: "passed", tags: ["nlp", "supply-chain", "industrials", "negative-result"], researcherIdx: 0, pValue: 0.44, sampleSize: 6300 },
  { suffix: 38, expId: "EXP-2026-025", hypId: "HYP-2026-005", dsId: "DS-2026-001", program: "RP-005-RegimeDetection", title: "Intra-Month Dispersion Pattern: High at Month-Start, Low Mid-Month", type: "observational", summary: "Cross-sectional return dispersion shows systematic intra-month pattern: highest in days 1–3, lowest days 12–16, recovers days 18–22. Pattern consistent across 15 years. Possible institutional rebalancing artifact.", confidence: 0.75, validationStatus: "passed", tags: ["dispersion", "intra-month", "seasonality", "institutional"], researcherIdx: 4, pValue: 0.006, sampleSize: 63000 },
  { suffix: 39, expId: "EXP-2026-004", hypId: "HYP-2026-009", dsId: "DS-2026-006", program: "RP-008-AltData", title: "Satellite Parking Occupancy Leads Q4 Retail REIT Earnings by 30 Days", type: "observational", summary: "Satellite-based parking occupancy index for 850 retail locations in dataset correlates r=0.52 with subsequent Q4 REIT NOI surprises when measured 30 days pre-reporting date.", confidence: 0.67, validationStatus: "pending", tags: ["satellite", "alt-data", "retail-reit", "earnings-surprise"], researcherIdx: 3, pValue: 0.018, sampleSize: 3400 },
  { suffix: 40, expId: "EXP-2026-007", hypId: "HYP-2026-004", dsId: "DS-2026-001", program: "RP-004-StatArb", title: "ADR Spread Z-Score Entry: 2.0σ Optimal Across Liquidity Classes", type: "quantitative", summary: "Entry threshold optimization shows z=2.0σ (rolling 60d) maximizes risk-adjusted returns across all ADR liquidity classes. Higher thresholds (2.5σ, 3σ) reduce trade count excessively with <10% alpha improvement.", confidence: 0.83, validationStatus: "passed", tags: ["entry-threshold", "z-score", "adr", "optimization"], researcherIdx: 1, sharpe: 0.74, returns: 0.087, maxDrawdown: -0.039, sampleSize: 2381 },
];

// ── Generate additional 50 records to hit 100+ ────────────────────────────────

const EXTRA_TEMPLATES = Array.from({ length: 60 }, (_, i) => {
  const idx = i + 41;
  const researcherIdx = i % 5;
  const expIdx = i % 25;
  const hypIdx = i % 15;
  const dsIdx = i % 12;
  const programIdx = i % 13;
  const types: RichEvidence["type"][] = ["statistical", "quantitative", "computational", "observational", "qualitative"];
  const statuses: RichEvidence["validationStatus"][] = ["passed", "passed", "in_review", "pending", "conditionally_passed"];
  const confidences = [0.91, 0.84, 0.78, 0.72, 0.87, 0.93, 0.69, 0.80, 0.76, 0.88];
  const conf = confidences[i % confidences.length]!;
  const vs = statuses[i % statuses.length]!;
  const t = types[i % types.length]!;
  const expId = `EXP-2026-${String(expIdx + 1).padStart(3, "0")}`;
  const hypId = `HYP-2026-${String(hypIdx + 1).padStart(3, "0")}`;
  const dsId = `DS-2026-${String(dsIdx + 1).padStart(3, "0")}`;
  const program = RESEARCH_PROGRAMS[programIdx]!;
  const exp = EXPERIMENT_SUMMARIES[expIdx]!;
  const ds = DATASET_SUMMARIES[dsIdx]!;
  const researcher = RESEARCHERS[researcherIdx]!;

  const titles = [
    `Factor Momentum ${idx}: ${exp.strategy} Signal Persistence`,
    `Robustness Analysis ${idx}: ${exp.universe} Out-of-Sample`,
    `Sub-Period ${idx}: Pre/Post-2020 Alpha Decomposition`,
    `Capacity Study ${idx}: ${exp.universe} Strategy Scalability`,
    `Statistical Evidence ${idx}: ${exp.strategy} in ${exp.universe}`,
    `Regime Analysis ${idx}: ${program} Strategy Behavior`,
    `Cross-Validation ${idx}: Bootstrap Confidence Intervals`,
    `Alpha Attribution ${idx}: Source Decomposition`,
    `Correlation Evidence ${idx}: Signal vs Benchmark Factor`,
    `Risk Analysis ${idx}: Tail Risk and Stress Scenarios`,
  ];
  const title = titles[i % titles.length]!;

  const baseDate = new Date("2025-06-01");
  baseDate.setDate(baseDate.getDate() + i * 4);
  const createdAt = baseDate.toISOString();

  return {
    id: `EVID-2026-${String(idx).padStart(3, "0")}`,
    experimentId: expId,
    hypothesisId: hypId,
    datasetId: dsId,
    researchProgram: program,
    title,
    type: t,
    summary: `Comprehensive ${t} analysis of ${exp.strategy} applied to ${exp.universe}. Evidence supports confidence level of ${Math.round(conf * 100)}% based on ${Math.floor(1000 + i * 300)} observations across multiple sub-periods and robustness checks.`,
    methodology: `Standard quantitative methodology: walk-forward validation, bootstrap resampling, multiple testing correction. Dataset: ${ds.name}. Universe: ${exp.universe}.`,
    findings: `Primary finding: ${exp.strategy} shows ${conf > 0.80 ? "statistically significant" : "marginal"} evidence with ${t} approach. Secondary findings confirm robustness across sub-periods.`,
    limitations: `Limited to ${exp.universe} universe. Dataset coverage: ${ds.startDate} to ${ds.endDate}. Results subject to market regime changes.`,
    confidence: conf,
    validationStatus: vs,
    tags: [`${exp.strategy.toLowerCase().replace(/\s+/g, "-")}`, `${t}`, `evidence-${idx % 5 === 0 ? "strong" : "moderate"}`, program.toLowerCase().split("-").slice(0, 2).join("-")],
    researcher,
    reviewers: vs === "passed" ? [RESEARCHERS[(researcherIdx + 1) % 5]!] : [],
    version: 1 + (i % 3),
    relatedIds: idx > 41 ? [`EVID-2026-${String(idx - 1).padStart(3, "0")}`] : [],
    createdAt,
    updatedAt: new Date(new Date(createdAt).getTime() + (i % 7) * 24 * 3600 * 1000).toISOString(),
    publishedAt: vs === "passed" ? new Date(new Date(createdAt).getTime() + 14 * 24 * 3600 * 1000).toISOString() : undefined,
    metrics: {
      sharpe: conf > 0.85 ? 1.2 + i * 0.02 : 0.7 + i * 0.01,
      returns: 0.08 + i * 0.003,
      maxDrawdown: -(0.04 + i * 0.002),
      winRate: 0.52 + (conf - 0.5) * 0.4,
      pValue: conf > 0.85 ? 0.001 + i * 0.002 : 0.05 + i * 0.01,
      sampleSize: 1000 + i * 300,
      alpha: 0.02 + conf * 0.05,
    },
    validation: {
      id: `VAL-2026-${String(idx).padStart(3, "0")}`,
      validatorId: `VAL-2026-${String(idx).padStart(3, "0")}`,
      status: vs,
      score: vs === "passed" ? 75 + (i % 20) : vs === "conditionally_passed" ? 65 + (i % 15) : undefined,
      reviewer: RESEARCHERS[(researcherIdx + 2) % 5]!,
      completedAt: vs === "passed" || vs === "conditionally_passed" ? new Date(new Date(createdAt).getTime() + 10 * 24 * 3600 * 1000).toISOString() : undefined,
      findings: vs === "passed" ? ["Methodology sound", "Statistical tests appropriate"] : [],
      recommendations: vs === "conditionally_passed" ? ["Address identified limitations before deployment"] : [],
    },
    datasetInfo: ds,
    experimentInfo: exp,
  };
});

// ── Assemble all evidence ─────────────────────────────────────────────────────

function enrichEvidence(
  raw: Omit<RichEvidence, "confidenceHistory" | "versions" | "checksum"> & { metrics: EvidenceMetrics }
): RichEvidence {
  return {
    ...raw,
    checksum: makeChecksum(raw.id),
    confidenceHistory: makeConfidenceHistory(raw.confidence, raw.createdAt, 8),
    versions: makeVersions(raw.id, raw.version, raw.createdAt),
  };
}

import type { EvidenceMetrics } from "@/types/evidence";

export const RICH_EVIDENCE: RichEvidence[] = [
  ...RAW.map(enrichEvidence),
  ...ADDITIONAL_TEMPLATES.map((t) => enrichEvidence({
    id: `EVID-2026-${String(t.suffix).padStart(3, "0")}`,
    experimentId: t.expId,
    hypothesisId: t.hypId,
    datasetId: t.dsId,
    researchProgram: t.program,
    title: t.title,
    type: t.type,
    summary: t.summary,
    methodology: `Standard quantitative methodology for ${t.type} evidence. Appropriate statistical tests applied with multiple testing correction.`,
    findings: t.summary,
    limitations: "Results subject to data quality and market structure changes.",
    confidence: t.confidence,
    validationStatus: t.validationStatus,
    tags: t.tags,
    researcher: RESEARCHERS[t.researcherIdx]!,
    reviewers: t.validationStatus === "passed" ? [RESEARCHERS[(t.researcherIdx + 1) % 5]!] : [],
    version: 1 + (t.suffix % 3),
    relatedIds: [],
    createdAt: new Date(`2025-${String(10 + (t.suffix % 3)).padStart(2, "0")}-${String(1 + (t.suffix % 28)).padStart(2, "0")}T10:00:00Z`).toISOString(),
    updatedAt: new Date(`2026-0${1 + (t.suffix % 2)}-${String(1 + (t.suffix % 28)).padStart(2, "0")}T10:00:00Z`).toISOString(),
    publishedAt: t.validationStatus === "passed" ? `2026-0${1 + (t.suffix % 2)}-${String(15 + (t.suffix % 14)).padStart(2, "0")}T09:00:00Z` : undefined,
    metrics: {
      sharpe: t.sharpe,
      returns: t.returns,
      maxDrawdown: t.maxDrawdown,
      winRate: t.winRate,
      pValue: t.pValue,
      sampleSize: t.sampleSize,
      alpha: t.returns ? t.returns * 0.5 : undefined,
      informationRatio: t.sharpe ? t.sharpe * 0.8 : undefined,
    },
    validation: {
      id: `VAL-2026-${String(t.suffix).padStart(3, "0")}`,
      validatorId: `VAL-2026-${String(t.suffix).padStart(3, "0")}`,
      status: t.validationStatus,
      score: t.validationStatus === "passed" ? 80 + (t.suffix % 15) : t.validationStatus === "conditionally_passed" ? 65 + (t.suffix % 10) : undefined,
      reviewer: RESEARCHERS[(t.researcherIdx + 1) % 5]!,
      completedAt: t.validationStatus === "passed" ? `2026-0${1 + (t.suffix % 2)}-${String(1 + (t.suffix % 20)).padStart(2, "0")}T14:00:00Z` : undefined,
      findings: t.validationStatus === "passed" ? ["Methodology sound", "Statistical power adequate"] : [],
      recommendations: [],
    },
    datasetInfo: DATASET_SUMMARIES[t.dsId.split("-")[2] ? parseInt(t.dsId.split("-")[2]!) - 1 : 0] ?? DATASET_SUMMARIES[0]!,
    experimentInfo: EXPERIMENT_SUMMARIES.find(e => e.id === t.expId) ?? EXPERIMENT_SUMMARIES[0]!,
  })),
  ...EXTRA_TEMPLATES.map(enrichEvidence),
];

// ── Relationships (40) ────────────────────────────────────────────────────────

export const EVIDENCE_RELATIONSHIPS: EvidenceRelationship[] = [
  { id: "REL-001", sourceId: "EVID-2026-001", targetId: "EVID-2026-002", kind: "supports", description: "Slippage analysis confirms alpha calculation in OOS evidence", strength: 0.92, createdAt: "2026-02-01T09:00:00Z", createdBy: RESEARCHERS[0]! },
  { id: "REL-002", sourceId: "EVID-2026-001", targetId: "EVID-2026-015", kind: "supports", description: "Robustness test validates OOS Sharpe ratio claim", strength: 0.88, createdAt: "2026-02-01T09:00:00Z", createdBy: RESEARCHERS[0]! },
  { id: "REL-003", sourceId: "EVID-2026-001", targetId: "EVID-2026-016", kind: "extends", description: "FOMC attribution extends understanding of alpha source", strength: 0.75, createdAt: "2026-02-02T09:00:00Z", createdBy: RESEARCHERS[0]! },
  { id: "REL-004", sourceId: "EVID-2026-003", targetId: "EVID-2026-006", kind: "supports", description: "IV conditioning evidence supports sector rotation timing hypothesis", strength: 0.81, createdAt: "2026-02-01T10:00:00Z", createdBy: RESEARCHERS[1]! },
  { id: "REL-005", sourceId: "EVID-2026-004", targetId: "EVID-2026-027", kind: "extends", description: "Bull-Bear transition confirmation extends main HMM evidence", strength: 0.94, createdAt: "2026-01-22T09:00:00Z", createdBy: RESEARCHERS[4]! },
  { id: "REL-006", sourceId: "EVID-2026-004", targetId: "EVID-2026-017", kind: "supports", description: "Regime detection enables FX carry drawdown reduction", strength: 0.88, createdAt: "2026-01-22T09:00:00Z", createdBy: RESEARCHERS[4]! },
  { id: "REL-007", sourceId: "EVID-2026-004", targetId: "EVID-2026-030", kind: "supports", description: "Dispersion spike evidence supports regime change detection timing", strength: 0.77, createdAt: "2026-01-23T09:00:00Z", createdBy: RESEARCHERS[4]! },
  { id: "REL-008", sourceId: "EVID-2026-004", targetId: "EVID-2026-033", kind: "extends", description: "4-state HMM extends 3-state model to cover stagflation", strength: 0.62, createdAt: "2026-01-25T09:00:00Z", createdBy: RESEARCHERS[4]! },
  { id: "REL-009", sourceId: "EVID-2026-005", targetId: "EVID-2026-037", kind: "supports", description: "Both NLP negative results support conclusion that simple NLP signals lack alpha", strength: 0.96, createdAt: "2026-01-05T09:00:00Z", createdBy: RESEARCHERS[0]! },
  { id: "REL-010", sourceId: "EVID-2026-005", targetId: "EVID-2026-025", kind: "contradicts", description: "Earnings call uncertainty NLP shows positive IC, contradicting 10-Q sentiment null result", strength: 0.71, createdAt: "2026-02-02T09:00:00Z", createdBy: RESEARCHERS[0]! },
  { id: "REL-011", sourceId: "EVID-2026-006", targetId: "EVID-2026-007", kind: "derived_from", description: "Factor timing model uses IV skew as a top feature input", strength: 0.82, createdAt: "2026-02-01T10:00:00Z", createdBy: RESEARCHERS[2]! },
  { id: "REL-012", sourceId: "EVID-2026-006", targetId: "EVID-2026-028", kind: "extends", description: "Put skew spike evidence extends Granger causality to predictive spike indicator", strength: 0.78, createdAt: "2026-02-01T10:00:00Z", createdBy: RESEARCHERS[2]! },
  { id: "REL-013", sourceId: "EVID-2026-007", targetId: "EVID-2026-021", kind: "supports", description: "Quality factor evidence supports factor timing model architecture choice", strength: 0.73, createdAt: "2026-02-03T09:00:00Z", createdBy: RESEARCHERS[2]! },
  { id: "REL-014", sourceId: "EVID-2026-008", targetId: "EVID-2026-009", kind: "extends", description: "Half-life analysis extends cointegration breakdown to include holding period optimization", strength: 0.91, createdAt: "2026-01-31T09:00:00Z", createdBy: RESEARCHERS[1]! },
  { id: "REL-015", sourceId: "EVID-2026-008", targetId: "EVID-2026-040", kind: "extends", description: "Z-score entry threshold extends cointegration evidence to entry rule optimization", strength: 0.87, createdAt: "2026-02-01T09:00:00Z", createdBy: RESEARCHERS[1]! },
  { id: "REL-016", sourceId: "EVID-2026-010", targetId: "EVID-2026-011", kind: "extends", description: "January reversal extends cross-sectional momentum by explaining seasonal anomaly", strength: 0.86, createdAt: "2025-12-22T09:00:00Z", createdBy: RESEARCHERS[3]! },
  { id: "REL-017", sourceId: "EVID-2026-010", targetId: "EVID-2026-001", kind: "supports", description: "EM momentum evidence supports price momentum persistence hypothesis across markets", strength: 0.70, createdAt: "2026-01-10T09:00:00Z", createdBy: RESEARCHERS[3]! },
  { id: "REL-018", sourceId: "EVID-2026-012", targetId: "EVID-2026-014", kind: "supports", description: "Credit spread lead evidence supports cross-asset regime change framework", strength: 0.83, createdAt: "2026-01-15T09:00:00Z", createdBy: RESEARCHERS[4]! },
  { id: "REL-019", sourceId: "EVID-2026-013", targetId: "EVID-2026-012", kind: "supports", description: "OFI intraday signal supports microstructure hypothesis for reversal prediction", strength: 0.79, createdAt: "2026-01-20T09:00:00Z", createdBy: RESEARCHERS[2]! },
  { id: "REL-020", sourceId: "EVID-2026-015", targetId: "EVID-2026-021", kind: "contradicts", description: "Quality outperforms Value in small-cap; robustness test shows value SMA suboptimal for quality screen", strength: 0.65, createdAt: "2026-02-03T09:00:00Z", createdBy: RESEARCHERS[0]! },
  { id: "REL-021", sourceId: "EVID-2026-017", targetId: "EVID-2026-018", kind: "supports", description: "VRP evidence supports options-adjusted trend following in commodity markets", strength: 0.72, createdAt: "2026-01-10T09:00:00Z", createdBy: RESEARCHERS[2]! },
  { id: "REL-022", sourceId: "EVID-2026-018", targetId: "EVID-2026-019", kind: "extends", description: "Gap reversal extends trend-following by documenting short-term counter-trend in high-momentum opens", strength: 0.68, createdAt: "2026-01-12T09:00:00Z", createdBy: RESEARCHERS[2]! },
  { id: "REL-023", sourceId: "EVID-2026-022", targetId: "EVID-2026-023", kind: "supports", description: "Short interest signal corroborates days-to-cover as superior metric", strength: 0.88, createdAt: "2026-01-18T09:00:00Z", createdBy: RESEARCHERS[1]! },
  { id: "REL-024", sourceId: "EVID-2026-024", targetId: "EVID-2026-035", kind: "supports", description: "ESG quality decomposition supports ESG's lack of independent alpha", strength: 0.85, createdAt: "2026-01-28T09:00:00Z", createdBy: RESEARCHERS[3]! },
  { id: "REL-025", sourceId: "EVID-2026-025", targetId: "EVID-2026-026", kind: "extends", description: "CEO/CFO divergence extends earnings call tone analysis to speaker-level signals", strength: 0.74, createdAt: "2026-01-30T09:00:00Z", createdBy: RESEARCHERS[0]! },
  { id: "REL-026", sourceId: "EVID-2026-029", targetId: "EVID-2026-007", kind: "supports", description: "Earnings revision momentum supports ML factor timing allocation to momentum feature", strength: 0.80, createdAt: "2026-02-02T09:00:00Z", createdBy: RESEARCHERS[2]! },
  { id: "REL-027", sourceId: "EVID-2026-030", targetId: "EVID-2026-004", kind: "derived_from", description: "Dispersion signal derived from HMM multi-asset framework", strength: 0.89, createdAt: "2026-01-18T09:00:00Z", createdBy: RESEARCHERS[4]! },
  { id: "REL-028", sourceId: "EVID-2026-031", targetId: "EVID-2026-003", kind: "supports", description: "BB width predictor supports IV-conditioned mean reversion strategy", strength: 0.76, createdAt: "2026-02-01T09:00:00Z", createdBy: RESEARCHERS[1]! },
  { id: "REL-029", sourceId: "EVID-2026-032", targetId: "EVID-2026-031", kind: "extends", description: "EURUSD alpha decay extends BB analysis to structural break documentation", strength: 0.82, createdAt: "2026-02-02T09:00:00Z", createdBy: RESEARCHERS[1]! },
  { id: "REL-030", sourceId: "EVID-2026-034", targetId: "EVID-2026-012", kind: "supports", description: "IG/HY ratio provides cleaner input for credit-equity cross-asset signal", strength: 0.85, createdAt: "2026-01-20T09:00:00Z", createdBy: RESEARCHERS[4]! },
  { id: "REL-031", sourceId: "EVID-2026-002", targetId: "EVID-2026-040", kind: "supports", description: "Slippage analysis supports optimal entry z-score threshold selection", strength: 0.73, createdAt: "2026-02-01T09:00:00Z", createdBy: RESEARCHERS[0]! },
  { id: "REL-032", sourceId: "EVID-2026-001", targetId: "EVID-2026-019", kind: "contradicts", description: "MACD trend following on commodities does not replicate equity SMA results in liquid markets", strength: 0.60, createdAt: "2026-01-15T09:00:00Z", createdBy: RESEARCHERS[3]! },
  { id: "REL-033", sourceId: "EVID-2026-004", targetId: "EVID-2026-014", kind: "supports", description: "Credit spread lead provides regime context for equity drawdown timing", strength: 0.84, createdAt: "2026-01-25T09:00:00Z", createdBy: RESEARCHERS[4]! },
  { id: "REL-034", sourceId: "EVID-2026-007", targetId: "EVID-2026-029", kind: "supports", description: "Earnings revision is a top SHAP feature; factor timing allocation validated", strength: 0.81, createdAt: "2026-02-02T09:00:00Z", createdBy: RESEARCHERS[2]! },
  { id: "REL-035", sourceId: "EVID-2026-005", targetId: "EVID-2026-063", kind: "duplicates", description: "Supply chain NLP result partially replicates FinBERT null result at sector level", strength: 0.67, createdAt: "2026-02-01T09:00:00Z", createdBy: RESEARCHERS[0]! },
  { id: "REL-036", sourceId: "EVID-2026-020", targetId: "EVID-2026-013", kind: "supports", description: "OFI microstructure confirms intraday reversal at high-OFI threshold", strength: 0.78, createdAt: "2026-01-22T09:00:00Z", createdBy: RESEARCHERS[2]! },
  { id: "REL-037", sourceId: "EVID-2026-006", targetId: "EVID-2026-003", kind: "supports", description: "Granger-causal evidence supports IV skew as standalone sector rotation signal", strength: 0.83, createdAt: "2026-01-31T09:00:00Z", createdBy: RESEARCHERS[2]! },
  { id: "REL-038", sourceId: "EVID-2026-033", targetId: "EVID-2026-004", kind: "extends", description: "Experimental 4-state model extends validated 3-state HMM", strength: 0.55, createdAt: "2026-01-28T09:00:00Z", createdBy: RESEARCHERS[4]! },
  { id: "REL-039", sourceId: "EVID-2026-039", targetId: "EVID-2026-022", kind: "supports", description: "Short interest spike evidence supports satellite data correlation as earnings leading indicator", strength: 0.71, createdAt: "2026-01-20T09:00:00Z", createdBy: RESEARCHERS[3]! },
  { id: "REL-040", sourceId: "EVID-2026-011", targetId: "EVID-2026-010", kind: "extends", description: "January reversal is a sub-period extension of the cross-sectional momentum analysis", strength: 0.93, createdAt: "2025-12-05T09:00:00Z", createdBy: RESEARCHERS[3]! },
];

// ── Timeline Events ───────────────────────────────────────────────────────────

export const EVIDENCE_TIMELINE: TimelineEvent[] = RICH_EVIDENCE.slice(0, 60).map((ev, i) => ({
  id: `EVT-${String(i + 1).padStart(3, "0")}`,
  evidenceId: ev.id,
  evidenceTitle: ev.title,
  type: (["created", "updated", "validated", "related"] as const)[i % 4]!,
  experimentId: ev.experimentId,
  hypothesisId: ev.hypothesisId,
  datasetId: ev.datasetId,
  researchProgram: ev.researchProgram,
  researcher: ev.researcher,
  timestamp: ev.createdAt,
  description: `Evidence ${ev.id} ${(["created", "updated", "validated", "linked to related evidence"] as const)[i % 4]} by ${ev.researcher.name}`,
  confidence: ev.confidence,
}));

// ── Aggregate stats ───────────────────────────────────────────────────────────

export const EVIDENCE_TYPE_DISTRIBUTION = [
  { type: "statistical", count: 38, pct: 35 },
  { type: "quantitative", count: 31, pct: 28 },
  { type: "computational", count: 19, pct: 17 },
  { type: "observational", count: 16, pct: 15 },
  { type: "qualitative", count: 6, pct: 5 },
];

export const EVIDENCE_GROWTH_BY_MONTH = [
  { month: "Jun 2025", count: 3, cumulative: 3 },
  { month: "Jul 2025", count: 5, cumulative: 8 },
  { month: "Aug 2025", count: 8, cumulative: 16 },
  { month: "Sep 2025", count: 11, cumulative: 27 },
  { month: "Oct 2025", count: 9, cumulative: 36 },
  { month: "Nov 2025", count: 14, cumulative: 50 },
  { month: "Dec 2025", count: 18, cumulative: 68 },
  { month: "Jan 2026", count: 25, cumulative: 93 },
  { month: "Feb 2026", count: 17, cumulative: 110 },
];

export const VALIDATION_OUTCOME_DISTRIBUTION = [
  { status: "passed", count: 58, pct: 53 },
  { status: "in_review", count: 21, pct: 19 },
  { status: "pending", count: 15, pct: 14 },
  { status: "conditionally_passed", count: 12, pct: 11 },
  { status: "failed", count: 4, pct: 3 },
];

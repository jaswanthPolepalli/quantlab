import type { Report } from "@/types";
import { RESEARCHERS } from "./researchers";

export const MOCK_REPORTS: Report[] = [
  {
    id: "RPT-2026-001",
    title: "QuantLab Research Review – Q4 2025",
    status: "published",
    author: RESEARCHERS[0]!,
    summary:
      "Comprehensive review of all Q4 2025 research activity: 12 experiments completed, 8 knowledge entries established, and 3 strategies cleared for systematic deployment.",
    tags: ["quarterly-review", "2025-q4", "summary"],
    experiments: ["EXP-2026-005", "EXP-2026-006"],
    createdAt: "2026-01-10T09:00:00Z",
    updatedAt: "2026-01-15T16:00:00Z",
    publishedAt: "2026-01-15T16:00:00Z",
    views: 47,
  },
  {
    id: "RPT-2026-002",
    title: "SMA Crossover Alpha Research Report",
    status: "published",
    author: RESEARCHERS[0]!,
    summary:
      "Full research report on SMA 20/50 crossover strategy on Russell 2000. Documents methodology, evidence, validation results, and implementation recommendations.",
    tags: ["momentum", "sma", "equities", "final-report"],
    experiments: ["EXP-2026-001"],
    createdAt: "2026-01-29T10:00:00Z",
    updatedAt: "2026-02-01T12:00:00Z",
    publishedAt: "2026-02-01T12:00:00Z",
    views: 23,
  },
  {
    id: "RPT-2026-003",
    title: "HMM Regime Detection – Research Summary",
    status: "published",
    author: RESEARCHERS[4]!,
    summary:
      "Final research documentation for the HMM-based macro regime detection system. Covers model design, empirical validation, and integration with multi-asset portfolio construction.",
    tags: ["hmm", "regime", "multi-asset", "final-report"],
    experiments: ["EXP-2026-005"],
    createdAt: "2026-01-20T09:00:00Z",
    updatedAt: "2026-01-22T14:00:00Z",
    publishedAt: "2026-01-22T14:00:00Z",
    views: 31,
  },
  {
    id: "RPT-2026-004",
    title: "NLP Sentiment Research – Null Result Documentation",
    status: "published",
    author: RESEARCHERS[0]!,
    summary:
      "Formal documentation of negative result: FinBERT sentiment from SEC 10-Q filings shows no predictive power for 5-day equity returns. Includes power analysis and robustness checks.",
    tags: ["nlp", "negative-result", "sec", "documentation"],
    experiments: ["EXP-2026-006"],
    createdAt: "2025-12-22T09:00:00Z",
    updatedAt: "2025-12-30T14:00:00Z",
    publishedAt: "2025-12-30T14:00:00Z",
    views: 19,
  },
  {
    id: "RPT-2026-005",
    title: "FX Mean Reversion Strategy – Interim Report",
    status: "draft",
    author: RESEARCHERS[1]!,
    summary:
      "Interim progress report on volatility-adjusted FX mean reversion strategy. Preliminary evidence suggests viability with IV conditioning. Full report pending experiment completion.",
    tags: ["fx", "mean-reversion", "interim"],
    experiments: ["EXP-2026-002"],
    createdAt: "2026-02-01T10:00:00Z",
    updatedAt: "2026-02-03T09:00:00Z",
    views: 0,
  },
  {
    id: "RPT-2026-006",
    title: "Alternative Data Landscape Survey – 2026",
    status: "draft",
    author: RESEARCHERS[3]!,
    summary:
      "Survey of alternative data sources currently evaluated by QuantLab. Covers satellite imagery, web scraping, credit card transactions, and geolocation data applications.",
    tags: ["alt-data", "survey", "2026"],
    experiments: ["EXP-2026-004"],
    createdAt: "2026-02-02T14:00:00Z",
    updatedAt: "2026-02-03T10:00:00Z",
    views: 0,
  },
];

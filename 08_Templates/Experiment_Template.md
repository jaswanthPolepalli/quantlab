# EXP-XXXX: [Short Experiment Title]

> **QuantLab Research Experiment Record**

---

## Metadata

| Field | Value |
|---|---|
| **Experiment ID** | EXP-XXXX |
| **Title** | [Short descriptive title] |
| **Research Area** | [e.g., Alpha Generation, Risk Modeling, Data Quality, Infrastructure] |
| **Status** | `Proposed` / `Running` / `Complete` / `Inconclusive` / `Abandoned` |
| **Owner** | [Name] |
| **Collaborators** | [Names] |
| **Start Date** | YYYY-MM-DD |
| **End Date** | YYYY-MM-DD |
| **Version** | v0.0.1 |
| **Tags** | [alpha, risk, ml, time-series, backtesting, ...] |

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Hypothesis](#2-hypothesis)
3. [Background](#3-background)
4. [Methodology](#4-methodology)
5. [Data Requirements](#5-data-requirements)
6. [Setup & Configuration](#6-setup--configuration)
7. [Results](#7-results)
8. [Analysis](#8-analysis)
9. [Conclusion](#9-conclusion)
10. [Next Steps](#10-next-steps)
11. [References](#11-references)

---

## 1. Purpose

> *What question is this experiment trying to answer? Why does it matter to QuantLab?*

Example: This experiment evaluates whether a momentum-adjusted mean reversion signal on intraday equity data produces statistically significant alpha over a 6-month out-of-sample period.

---

## 2. Hypothesis

> *State the specific, falsifiable hypothesis.*

**Null Hypothesis (H₀):**
[e.g., The proposed signal produces no statistically significant excess return over the benchmark.]

**Alternative Hypothesis (H₁):**
[e.g., The proposed signal produces a Sharpe ratio ≥ 0.8 on out-of-sample data.]

**Expected Outcome:**
[Brief statement of what you expect to observe and why.]

---

## 3. Background

> *What prior work, research, or intuition motivates this experiment?*

- Prior experiments: [EXP-XXXX, EXP-XXXX]
- Research papers or references: [Citation or link]
- Internal context: [Why now? What triggered this investigation?]

---

## 4. Methodology

> *Describe the experimental method in sufficient detail that it can be reproduced.*

### 4.1 Approach

[Describe the method, model, or technique being tested.]

### 4.2 Universe / Scope

| Parameter | Value |
|---|---|
| Asset class | [Equities / Futures / Options / FX / Crypto] |
| Universe | [e.g., S&P 500 constituents] |
| Frequency | [e.g., Daily / Intraday 1-min] |
| In-sample period | YYYY-MM-DD to YYYY-MM-DD |
| Out-of-sample period | YYYY-MM-DD to YYYY-MM-DD |

### 4.3 Evaluation Metrics

| Metric | Target Threshold |
|---|---|
| Sharpe Ratio | ≥ 0.8 |
| Max Drawdown | ≤ 15% |
| Hit Rate | ≥ 52% |
| [Custom metric] | [Target] |

---

## 5. Data Requirements

| Data Source | Description | Availability | Quality Notes |
|---|---|---|---|
| [Source 1] | [Description] | ✅ / ⚠️ / ❌ | [Notes] |
| [Source 2] | [Description] | ✅ / ⚠️ / ❌ | [Notes] |

---

## 6. Setup & Configuration

> *Parameters, configurations, or constraints used in the experiment run.*

```
Parameter 1: [value]
Parameter 2: [value]
Parameter 3: [value]
```

**Assumptions:**
- [Assumption 1]
- [Assumption 2]

**Known Limitations:**
- [Limitation 1]
- [Limitation 2]

---

## 7. Results

> *(Filled in after experiment runs)*

### 7.1 Summary Statistics

| Metric | In-Sample | Out-of-Sample | Benchmark |
|---|---|---|---|
| Sharpe Ratio | — | — | — |
| Annual Return | — | — | — |
| Max Drawdown | — | — | — |
| Volatility | — | — | — |
| Hit Rate | — | — | — |

### 7.2 Observations

-
-
-

---

## 8. Analysis

> *Interpret the results. What do the numbers mean?*

### 8.1 Hypothesis Evaluation

- H₀ status: `Rejected` / `Failed to Reject`
- H₁ status: `Supported` / `Not Supported`

### 8.2 Key Findings

-
-

### 8.3 Anomalies / Unexpected Observations

-
-

---

## 9. Conclusion

> *Final conclusion. Was the experiment successful? What did you learn?*

**Verdict:** `Positive` / `Negative` / `Inconclusive`

[2–3 sentences summarizing the outcome and its meaning for QuantLab.]

---

## 10. Next Steps

| Action | Owner | Target Date |
|---|---|---|
| [Follow-on experiment or task] | [Name] | YYYY-MM-DD |
| [Production candidate consideration] | [Name] | YYYY-MM-DD |

---

## 11. References

- [Research paper or external resource]
- [Related internal experiment: EXP-XXXX]
- [Data source documentation]

---

*All experiments are tracked in `06_Research/Experiment_Index.md`. Results must be recorded regardless of outcome — negative results are equally valuable.*

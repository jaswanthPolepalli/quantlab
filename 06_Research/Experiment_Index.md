# Experiment Index — QuantLab

---

## Metadata

| Field | Value |
|---|---|
| **Document** | Experiment Index |
| **Project** | QuantLab |
| **Version** | v0.1.0 |
| **Status** | `Active` |
| **Owner** | Research Lead (TBD) |
| **Date** | 2026-08-27 |
| **Update Cadence** | Updated with every new or completed experiment |

---

## Purpose

The Experiment Index is the canonical registry of all quantitative research experiments conducted within QuantLab. Every experiment — regardless of outcome — must be recorded here.

This index enables:
- Discovery of prior work before starting new research
- Prevention of duplicate experiments
- A compounding knowledge base over time
- Auditability of all research conducted on QuantLab infrastructure

---

## How to Use This Index

1. **Before starting an experiment:** Search this index to check if the hypothesis has been tested before
2. **When starting an experiment:** Add a row to the Active Experiments table with status `Running`
3. **When an experiment is complete:** Update the row status and add the result summary
4. **Experiment records:** Stored in `06_Research/` with naming `EXP-XXXX_Short-Title.md`

---

## Status Legend

| Status | Meaning |
|---|---|
| 🟡 Proposed | Hypothesis identified; not yet started |
| 🔵 Running | Experiment actively in progress |
| ✅ Complete — Positive | Results met pre-defined success criteria |
| ➖ Complete — Inconclusive | Results neither clearly confirmed nor refuted hypothesis |
| ❌ Complete — Negative | Results did not meet success criteria; hypothesis rejected |
| ⚠️ Abandoned | Experiment stopped before completion; reason documented |

---

## Active Experiments

| EXP ID | Title | Research Area | Owner | Start Date | Status | Notes |
|---|---|---|---|---|---|---|
| *(No active experiments — research platform begins in Phase 3)* | — | — | — | — | — | — |

---

## Completed Experiments

### Positive Results ✅

| EXP ID | Title | Research Area | Sharpe (OOS) | Date | Record |
|---|---|---|---|---|---|
| *(None yet)* | — | — | — | — | — |

---

### Negative Results ❌

| EXP ID | Title | Research Area | Key Finding | Date | Record |
|---|---|---|---|---|---|
| *(None yet)* | — | — | — | — | — |

---

### Inconclusive Results ➖

| EXP ID | Title | Research Area | Key Finding | Date | Record |
|---|---|---|---|---|---|
| *(None yet)* | — | — | — | — | — |

---

### Abandoned Experiments ⚠️

| EXP ID | Title | Reason Abandoned | Date | Record |
|---|---|---|---|---|
| *(None yet)* | — | — | — | — |

---

## Research Area Summary

| Research Area | Total Experiments | Positive | Negative | Inconclusive | In Progress |
|---|---|---|---|---|---|
| Equity Momentum | 0 | 0 | 0 | 0 | 0 |
| Mean Reversion | 0 | 0 | 0 | 0 | 0 |
| Quality Factors | 0 | 0 | 0 | 0 | 0 |
| Alternative Data | 0 | 0 | 0 | 0 | 0 |
| Risk Models | 0 | 0 | 0 | 0 | 0 |
| Portfolio Construction | 0 | 0 | 0 | 0 | 0 |
| ML Signals | 0 | 0 | 0 | 0 | 0 |
| Market Microstructure | 0 | 0 | 0 | 0 | 0 |
| **Total** | **0** | **0** | **0** | **0** | **0** |

---

## Production Pipeline Tracker

> *Experiments that have passed peer review and entered the research-to-production pipeline.*

| EXP ID | Signal Name | Stage | Owner | Target Date | Notes |
|---|---|---|---|---|---|
| *(None yet)* | — | — | — | — | — |

**Pipeline Stages:** `Research Complete` → `Production Review` → `Implementation` → `Shadow Mode` → `Live`

---

## Experiment Numbering Convention

```
EXP-XXXX

Where XXXX is a 4-digit sequential number starting at 0001.

Example: EXP-0001, EXP-0002, EXP-0042
```

---

## Experiment Record Template

All experiment records use `08_Templates/Experiment_Template.md`.

**Naming convention for experiment files:**
```
EXP-XXXX_Short-Descriptive-Title.md

Example: EXP-0001_Equity-12-1-Momentum-US-Large-Cap.md
```

---

## Key Learnings Log

> *Summary of major insights from the research program — updated quarterly by the Research Lead.*

| Date | Learning | Source Experiments |
|---|---|---|
| *(To be populated as experiments are completed)* | — | — |

---

*The Experiment Index is owned by the Research Lead. Every experiment must be indexed here, regardless of outcome. Negative results are a first-class artifact of the research program.*

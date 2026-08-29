# RP-001 – Simple Moving Average Crossover Research

**Program ID:** RP-001  
**Version:** 1.0.0  
**Status:** Approved  
**Owner:** Chief Quant Officer  

---

## Overview

RP-001 is the first institutional-grade research study executed on the QuantLab
platform.  It answers the primary research question:

> **Does a Simple Moving Average crossover provide statistically meaningful predictive
> information on historical OHLCV price data?**

The study produces reproducible scientific evidence using **only the existing QuantLab
platform packages** — no new infrastructure is created.

---

## Quick Start

```bash
# From the quantlab/ workspace root:
python research-programs/RP-001-SMA-Crossover/run_research.py
```

The script:
1. Loads the sample OHLCV dataset
2. Computes SMA-20 and SMA-50
3. Generates crossover signals
4. Registers a Hypothesis and Experiment
5. Executes the Experiment
6. Persists Evidence (checksum-verified)
7. Runs Validation
8. Generates the Research Report (`reports/RP-001-report.md`)
9. Exits with code `0`

---

## Project Structure

```
RP-001-SMA-Crossover/
├── README.md               ← This file
├── hypothesis.md           ← Hypothesis document (H₀, H₁, success/failure criteria)
├── research_plan.md        ← Step-by-step research plan
├── experiment.yaml         ← Pinned configuration snapshot
├── pyproject.toml          ← Package config, test config
├── run_research.py         ← Entry point (one-command workflow)
├── datasets/               ← Dataset artifacts (symlinks or copies)
├── evidence/               ← Evidence store (auto-populated)
├── results/                ← Raw result artifacts
├── reports/
│   └── RP-001-report.md    ← Generated Markdown report
├── validation/             ← Validation artifacts
└── tests/
    ├── __init__.py
    ├── conftest.py         ← Shared fixtures (dataset, workspace, dispatcher)
    ├── test_dataset.py     ← Dataset loading and checksum tests
    ├── test_features.py    ← SMA computation and crossover signal tests
    ├── test_experiment.py  ← Hypothesis/Experiment registration and execution tests
    ├── test_evidence.py    ← Evidence persistence and immutability tests
    ├── test_validation.py  ← Validation workflow tests
    ├── test_report.py      ← Report generation and Markdown rendering tests
    └── test_e2e.py         ← End-to-end workflow and failure-scenario tests
```

---

## Packages Used

| Package | Purpose |
|---|---|
| `quantlab-kernel` | Event dispatcher, structured logging |
| `quantlab-data-loader` | OHLCV CSV ingestion, schema validation |
| `quantlab-features` | SMA computation (window-configurable rolling mean) |
| `quantlab-experiment-engine` | Hypothesis, Experiment, ExperimentRunner, ExperimentRegistry |
| `quantlab-evidence-store` | Immutable evidence persistence, checksum, versioning |
| `quantlab-validation-engine` | Validation domain model, ValidationRegistry |
| `quantlab-research-workspace` | End-to-end orchestration, Markdown report generation |

---

## Features Computed

| Feature | Window | Output Column | Description |
|---|---|---|---|
| SMA | 20 | `sma_20` | 20-period rolling mean of `close` |
| SMA | 50 | `sma_50` | 50-period rolling mean of `close` |
| Crossover Signal | — | `crossover_signal` | +1 bullish, -1 bearish, 0 neutral/NaN |

---

## Running Tests

```bash
# From the RP-001 directory:
cd research-programs/RP-001-SMA-Crossover
pytest --import-mode=importlib -v
```

Or from the workspace root with the shared `pytest.ini`:

```bash
cd quantlab/
pytest research-programs/RP-001-SMA-Crossover/tests/ --import-mode=importlib -v
```

**Coverage target:** ≥ 95 %

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `RP001_DATASET_PATH` | `packages/data-loader/tests/fixtures/sample_ohlcv.csv` | Override dataset path |
| `RP001_EVIDENCE_ROOT` | `research-programs/RP-001-SMA-Crossover/evidence` | Override evidence store root |
| `RP001_REPORT_PATH` | `research-programs/RP-001-SMA-Crossover/reports/RP-001-report.md` | Override report output path |

---

## Research Outputs

| Artifact | Location | Description |
|---|---|---|
| Research Report | `reports/RP-001-report.md` | Full Markdown research report |
| Evidence Store | `evidence/` | Checksum-verified JSON evidence records |
| Hypothesis | In-memory / report | Registered hypothesis with H₀, H₁, criteria |
| Experiment | In-memory / report | Registered experiment with all traceability fields |

---

## Limitations

- The sample OHLCV dataset contains 102 rows — insufficient for statistical
  significance testing.
- No out-of-sample holdout is applied at this stage.
- The confidence score is a placeholder (ratio of valid-SMA-50 rows to total rows),
  not a p-value or Sharpe ratio.
- Git commit defaults to `"unknown"` if `git` is unavailable.

---

## Recommended Next Steps

| Program | Description |
|---|---|
| RP-002 | Multi-asset dataset extension (> 5 symbols, > 500 rows each) |
| RP-003 | Walk-forward validation for out-of-sample signal persistence |
| RP-004 | Bias-detection validation (look-ahead, survivorship) |
| RP-005 | Parametric window sweep (10/30, 20/50, 50/200) |
| RP-006 | Statistical significance testing (t-test / chi-square on directional accuracy) |

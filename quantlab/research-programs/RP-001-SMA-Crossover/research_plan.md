# RP-001 – Research Plan

**Program ID:** RP-001  
**Version:** 1.0.0  
**Status:** Approved  

---

## 1. Objective

Produce a single, reproducible, institution-grade research study that answers the
primary research question using the existing QuantLab platform packages.  No new
infrastructure is created.

---

## 2. Packages Used

| Package | Role |
|---|---|
| `quantlab-kernel` | Event dispatcher, structured logging |
| `quantlab-data-loader` | OHLCV CSV ingestion, schema validation, missing-value handling |
| `quantlab-features` | SMA-20 and SMA-50 computation |
| `quantlab-experiment-engine` | Hypothesis registration, experiment lifecycle, runner |
| `quantlab-evidence-store` | Immutable evidence persistence and checksum verification |
| `quantlab-validation-engine` | Validation domain model and registry |
| `quantlab-research-workspace` | End-to-end orchestration, report generation |

---

## 3. Dataset

- **Source:** `packages/data-loader/tests/fixtures/sample_ohlcv.csv`
- **Columns:** `timestamp`, `open`, `high`, `low`, `close`, `volume`
- **Dataset version recorded:** `ohlcv-sample-v1.0`
- **Checksum:** computed at runtime via SHA-256 of raw CSV bytes
- **Row count, date range, and missing-value counts:** recorded in experiment parameters

---

## 4. Feature Engineering

| Feature | Window | Output Column | Library |
|---|---|---|---|
| Simple Moving Average | 20 | `sma_20` | `quantlab-features` |
| Simple Moving Average | 50 | `sma_50` | `quantlab-features` |
| Crossover Signal | — | `crossover_signal` | Computed in `run_research.py` |

**Crossover signal definition:**  
`crossover_signal = +1` when `sma_20 > sma_50`, `-1` when `sma_20 < sma_50`, `0` when equal or either is NaN.

---

## 5. Experiment Configuration

| Field | Value |
|---|---|
| Configuration version | `cfg-rp001-v1.0` |
| Dataset version | `ohlcv-sample-v1.0` |
| Feature versions | `sma_20=1.0.0`, `sma_50=1.0.0` |
| Random seed | `42` |
| Git commit | Captured at runtime |

---

## 6. Execution Steps

1. **Load** the OHLCV dataset via `CSVLoader`.
2. **Record** dataset metadata (checksum, row count, date range, missing values).
3. **Compute** SMA-20 and SMA-50 via `SimpleMovingAverage`.
4. **Generate** crossover signals.
5. **Register** a `Hypothesis` in the `ResearchWorkspace`.
6. **Create and register** an `Experiment` with all traceability fields.
7. **Execute** the experiment via the `ExperimentRunner`.
8. **Store** evidence via the `EvidenceStore`.
9. **Run** validation via the `ValidationRegistry`.
10. **Generate** the research report as Markdown.
11. **Exit** with code 0.

---

## 7. Validation Plan

- **Type:** `CONFIDENCE` (placeholder confidence score of `0.5` – statistical methods not implemented).
- **Warnings recorded:** if fewer than 50 crossover events detected.
- **Metadata captured:** dataset version, feature versions, git commit, Python version, platform.

---

## 8. Evidence Plan

- One `Evidence` record per experiment run.
- Evidence fields: `experiment_id`, `hypothesis_id`, `dataset_version`, `feature_versions`,
  `configuration_version`, `git_commit`, `parameters`, `metrics`, `tags`, `notes`.
- Checksum verified after save via `evidence.verify_checksum()`.
- Immutability enforced: re-saving the same ID raises `EvidenceAlreadyExistsException`.

---

## 9. Report Sections

1. Executive Summary
2. Research Question
3. Hypothesis
4. Dataset Summary
5. Experiment Configuration
6. Feature Summary
7. Evidence Summary
8. Validation Summary
9. Limitations
10. Threats to Validity
11. Conclusions
12. Recommended Next Experiments

---

## 10. Quality Gates

| Gate | Target |
|---|---|
| Test coverage | ≥ 95 % |
| Lint (ruff) | Zero violations |
| Formatting (black / ruff format) | Pass |
| All tests | Pass |
| Evidence checksum | Verified |
| Report generated | Yes |

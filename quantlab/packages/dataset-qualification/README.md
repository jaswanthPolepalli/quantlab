# quantlab-dataset-qualification

> **Dataset Qualification Framework** for QuantLab Research Programs.
>
> *Prevent invalid scientific experiments by evaluating whether a dataset is scientifically suitable before any experiment executes.*

---

## Overview

The Dataset Qualification Framework implements **RP-001.1** of the QuantLab Research Program. Before an experiment can proceed, the framework evaluates the dataset against a battery of scientific quality checks and produces an immutable **Qualification Report** that captures the overall suitability verdict, per-check results, dataset statistics, and researcher-facing recommendations.

---

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.13 |
| DataFrame engine | pandas ≥ 2.0 |
| Domain models | Pydantic v2 (immutable, validated) |
| Logging | Kernel logging (`get_logger`) |
| Events | Kernel `EventDispatcher` |
| Evidence persistence | JSON filesystem (atomic write/rename) |
| Tests | pytest + pytest-cov (≥ 95% coverage) |
| Build | Hatchling |

---

## Qualification Checks

| Check | ID | Trigger |
|---|---|---|
| Row Count | `row_count` | FAIL < 50 rows; WARNING < 100 rows |
| Missing Values | `missing_values` | FAIL ≥ 20%; WARNING ≥ 5% |
| Duplicate Rows | `duplicate_rows` | FAIL ≥ 5%; WARNING ≥ 1% |
| Date Gaps | `date_gaps` | WARNING / FAIL on calendar gaps > 7 days |
| Constant Columns | `constant_columns` | WARNING on zero-variance columns |
| Low Variance | `low_variance` | WARNING on CV < 1% columns |
| Price Drift | `price_drift` | WARNING ≥ 80%; FAIL ≥ 200% cumulative drift |
| Monotonic Behaviour | `monotonic_behaviour` | WARNING on strictly monotonic close price |
| Outlier Detection | `outliers` | IQR × 3 fence; WARNING ≥ 5 outliers; FAIL ≥ 5% |
| Feature Availability | `feature_availability` | FAIL on missing required columns |
| Target Leakage | `target_leakage` | WARNING on leakage-pattern column names |
| Lookahead Risk | `lookahead_risk` | WARNING on unsorted or future timestamps |

---

## Qualification Status

| Status | Meaning |
|---|---|
| `PASS` | Dataset meets all thresholds; suitable for experimentation |
| `WARNING` | Dataset has issues that reduce scientific rigour but is usable with caution |
| `FAIL` | Dataset is unsuitable; experiment must **not** proceed |

---

## Suitability Score (0–100)

Weighted composite score across all checks:

- `PASS` check → full weight
- `WARNING` check → half weight  
- `FAIL` check → zero weight; overall status = FAIL

---

## Events

| Event | Published when |
|---|---|
| `dataset.qualified` | `overall_status` is PASS or WARNING |
| `dataset.rejected` | `overall_status` is FAIL |

---

## Quick Start

```python
import pandas as pd
from kernel.events import EventDispatcher
from quantlab_dataset_qualification import (
    DatasetQualifier,
    QualificationConfig,
    QualificationStatus,
)

dispatcher = EventDispatcher()

config = QualificationConfig(
    min_rows=50,
    warn_rows=100,
    required_features=["open", "high", "low", "close", "volume"],
    evidence_dir="./qualification-reports",   # optional: persist JSON report
)

qualifier = DatasetQualifier(dispatcher=dispatcher, config=config)

df = pd.read_csv("my_dataset.csv")
report = qualifier.qualify(df, dataset_id="my-dataset-v1.0")

print(report.overall_status)       # PASS / WARNING / FAIL
print(report.suitability_score)    # 0–100
print(report.warnings)             # tuple of advisory messages
print(report.failures)             # tuple of blocking messages
print(report.recommendations)      # tuple of action items
```

---

## RP-001 Demonstration

Qualifies the existing RP-001 sample OHLCV dataset.

**Expected result: `WARNING` – Monotonic trend detected.**

```bash
python packages/dataset-qualification/examples/example_qualify_rp001.py
```

Sample output:

```
══════════════════════════════════════════════════════════════════════
QuantLab – Dataset Qualification Framework
Qualifying: RP-001 Sample OHLCV Dataset
══════════════════════════════════════════════════════════════════════

[1] Loading dataset from: packages/data-loader/tests/fixtures/sample_ohlcv.csv
    Rows: 101 | Columns: ['timestamp', 'open', 'high', 'low', 'close', 'volume']

[2] Running qualification checks…
[EVENT] dataset.qualified – score=72.5

──────────────────────────────────────────────────────────────────────
QUALIFICATION REPORT SUMMARY
──────────────────────────────────────────────────────────────────────
  Overall Status   : WARNING
  Suitability Score: 72.5 / 100

  Warnings:
    ⚠ Dataset is monotonic (increasing close price). Monotonic trend detected.
    ⚠ High price drift: 65.41%. Consider including bearish regime…

  Recommendations:
    → Dataset is monotonic. Include bearish regime.
    → Add sideways market data.
    → Include bearish regime to reduce price drift bias.

✓ Assertion passed: Expected WARNING – Monotonic trend detected.
```

---

## Qualification Report Fields

| Field | Type | Description |
|---|---|---|
| `report_id` | `str` | UUID of this report |
| `dataset_id` | `str` | Caller-supplied dataset identifier |
| `qualified_at` | `datetime` | UTC timestamp of qualification |
| `overall_status` | `QualificationStatus` | PASS / WARNING / FAIL |
| `suitability_score` | `float` | Composite score 0–100 |
| `warnings` | `tuple[str, ...]` | Non-blocking advisory messages |
| `failures` | `tuple[str, ...]` | Blocking disqualification reasons |
| `recommendations` | `tuple[str, ...]` | Researcher action items |
| `dataset_statistics` | `DatasetStatistics` | Scalar dataset statistics |
| `check_results` | `tuple[CheckResult, ...]` | Per-check detail records |

---

## QualificationConfig Parameters

| Parameter | Default | Description |
|---|---|---|
| `min_rows` | `50` | FAIL below this row count |
| `warn_rows` | `100` | WARNING below this row count |
| `missing_fail_pct` | `20.0` | FAIL above this NaN % |
| `missing_warn_pct` | `5.0` | WARNING above this NaN % |
| `duplicate_fail_pct` | `5.0` | FAIL above this duplicate % |
| `duplicate_warn_pct` | `1.0` | WARNING above this duplicate % |
| `max_gap_days` | `7` | Calendar days before gap is flagged |
| `price_col` | `"close"` | Price column for drift/monotonic/outlier checks |
| `timestamp_col` | `"timestamp"` | Timestamp column for date checks |
| `required_features` | `["open","high","low","close","volume"]` | Columns that must exist |
| `drift_warn_pct` | `80.0` | WARNING threshold for cumulative price drift |
| `drift_fail_pct` | `200.0` | FAIL threshold for cumulative price drift |
| `outlier_iqr_multiplier` | `3.0` | IQR fence multiplier for outlier detection |
| `evidence_dir` | `None` | If set, persists the report JSON here |
| `enabled_checks` | `None` | Subset of check names; `None` runs all |

---

## Package Structure

```
packages/dataset-qualification/
├── src/
│   └── quantlab_dataset_qualification/
│       ├── __init__.py         ← public API
│       ├── checks.py           ← 12 individual check functions
│       ├── exceptions.py       ← domain exceptions
│       ├── qualifier.py        ← DatasetQualifier + QualificationConfig
│       ├── report.py           ← QualificationReport + CheckResult + DatasetStatistics
│       ├── status.py           ← QualificationStatus enum
│       └── version.py
├── tests/
│   ├── conftest.py
│   ├── test_checks.py          ← unit tests for all 12 checks
│   ├── test_exceptions.py
│   ├── test_public_api.py
│   ├── test_qualifier.py       ← unit + integration tests incl. RP-001 demo
│   ├── test_report.py
│   ├── test_statistics.py
│   └── test_status.py
├── examples/
│   └── example_qualify_rp001.py
├── pyproject.toml
└── README.md
```

---

## Running Tests

```bash
cd packages/dataset-qualification
pip install -e ".[dev]" -e "../kernel" -e "../data-loader"
pytest
```

Coverage target: **≥ 95%**

---

## Logging

All operations are instrumented via the Kernel logging subsystem:

```
quantlab.dataset_qualification.qualifier – INFO/DEBUG/WARNING
```

---

## Evidence Persistence

When `evidence_dir` is configured, the qualification report is written atomically as:

```
<evidence_dir>/qualification_<report_id>.json
```

The file is written via a temporary-file-plus-rename pattern to guarantee atomicity.

---

## DO NOT

- Do **not** execute experiments — only qualify datasets.
- Do **not** compute indicators — only assess raw dataset suitability.
- Do **not** perform validation — use `quantlab-validation-engine` for that.

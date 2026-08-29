# Research Report

![status](https://img.shields.io/badge/status-COMPLETED-brightgreen) ![status](https://img.shields.io/badge/status-WARNING-yellow)

**Report ID:** `8f93befd-7245-4b2a-bb82-23a49dcec3ab`  
**Generated:** 2026-08-27T19:05:05.792870+00:00  
**Experiment:** RP-001-SMA-Crossover-v1  
**Hypothesis:** SMA-20/SMA-50 crossover carries non-random directional information

## Table of Contents

1. [Hypothesis](#hypothesis)
2. [Experiment Metadata](#experiment-metadata)
3. [Evidence Summary](#evidence-summary)
4. [Validation Summary](#validation-summary)
5. [Conclusions](#conclusions)
6. [Warnings](#warnings)
7. [Recommendations](#recommendations)

## Hypothesis

| Field | Value |
| --- | --- |
| ID | `45bad453-c7b4-4430-8a2e-82f26a117e21` |
| Title | SMA-20/SMA-50 crossover carries non-random directional information |
| Author | QuantLab RP-001 Runner |
| Created | 2026-08-27T19:05:05.790150+00:00 |

A 20-period SMA / 50-period SMA crossover applied to the daily close price of the QuantLab sample OHLCV dataset encodes directional information that is systematically non-random with respect to subsequent price movement.

**Assumptions:**
- The close price column is free of look-ahead bias within each row.
- The rolling SMA window uses only past observations.
- The sample dataset is representative of the studied asset class.

**Expected Outcomes:**
- SMA-20 and SMA-50 are computable on the full dataset without exceptions.
- Crossover signals are generated for all rows where both SMAs have valid values.
- At least one crossover event is observable in the historical series.

**Success Criteria:**
- SMA-20 and SMA-50 computed without error.
- Crossover signal column present in enriched DataFrame.
- Evidence persisted and checksum verified.
- Validation completes without FAILED status.
- Research report generated successfully.

## Experiment Metadata

| Field | Value |
| --- | --- |
| Experiment ID | `378f33e3-6371-4fa7-9717-0ad4848e38f7` |
| Hypothesis ID | `45bad453-c7b4-4430-8a2e-82f26a117e21` |
| Name | RP-001-SMA-Crossover-v1 |
| Dataset Version | ohlcv-sample-v1.0 |
| Configuration Version | cfg-rp001-v1.0 |
| Git Commit | `unknown` |
| Random Seed | 42 |
| Status | COMPLETED |
| Start Time | 2026-08-27T19:05:05.791199+00:00 |
| End Time | 2026-08-27T19:05:05.791268+00:00 |
| Duration | 0.1 ms |

**Parameters:**

| Parameter | Value |
| --- | --- |
| dataset_checksum | `'e99a17d129156f3ccd07327f5a95970e942719a7ff87941ef28b90dbc12066e2'` |
| dataset_path | `'/Users/jaswanth-6838/Documents/Jaswanth/quantlab-workspace/quantlab/packages/data-loader/tests/fixtures/sample_ohlcv.csv'` |
| dataset_rows | `100` |
| date_range_end | `'2024-05-22T00:00:00'` |
| date_range_start | `'2024-01-02T00:00:00'` |
| fast_window | `20` |
| input_column | `'close'` |
| missing_values_total | `0` |
| slow_window | `50` |

**Metrics:**

| Metric | Value |
| --- | --- |
| bearish_pct | 0 |
| bearish_signal_rows | 0 |
| bullish_pct | 51 |
| bullish_signal_rows | 51 |
| crossover_events | 0 |
| missing_values_total | 0 |
| signal_coverage_pct | 51 |
| sma_20_valid_rows | 81 |
| sma_50_valid_rows | 51 |
| total_rows | 100 |

## Evidence Summary

| Field | Value |
| --- | --- |
| Evidence ID | `6f20fd28-fac4-4ddf-b957-54e7b18645e6` |
| Experiment ID | `378f33e3-6371-4fa7-9717-0ad4848e38f7` |
| Hypothesis ID | `45bad453-c7b4-4430-8a2e-82f26a117e21` |
| Dataset Version | ohlcv-sample-v1.0 |
| Configuration Version | cfg-rp001-v1.0 |
| Git Commit | `unknown` |
| Version | 1 |
| Tags | sma, crossover, rp-001, v1.0 |

**Metrics:**

| Metric | Value |
| --- | --- |
| bearish_pct | 0 |
| bearish_signal_rows | 0 |
| bullish_pct | 51 |
| bullish_signal_rows | 51 |
| crossover_events | 0 |
| missing_values_total | 0 |
| signal_coverage_pct | 51 |
| sma_20_valid_rows | 81 |
| sma_50_valid_rows | 51 |
| total_rows | 100 |

**Notes:** RP-001 SMA crossover study. Dataset rows: 100. Crossover events: 0.

## Validation Summary

| Field | Value |
| --- | --- |
| Validation ID | `7441d508-18f4-4aec-9759-dec6a29b5faf` |
| Type | CONFIDENCE |
| Status | WARNING |
| Confidence Score | 0.5100 |

**Metrics:**

| Metric | Value |
| --- | --- |
| crossover_events | 0 |
| sma_20_valid_rows | 81 |
| sma_50_valid_rows | 51 |

**Summary:** SMA crossover validation completed with status WARNING. Detected 0 crossover event(s) from 100 rows.

**Warnings:**

> ⚠️  No crossover events detected in this dataset (0). The price series may be monotonically trending. Extend to a longer or multi-directional dataset to observe crossovers.

**Recommendations:**

- Extend to a multi-year, multi-asset dataset for statistical power.
- Apply walk-forward validation to measure out-of-sample signal persistence.
- Add bias-detection validation (RP-002/RP-003).

## Conclusions

- The SMA-20 and SMA-50 were computed successfully on 100 rows without exception.
- SMA-50 produced 51 valid values (51.0% of rows).
- 0 directional crossover event(s) were detected.
- Bullish (sma_20 > sma_50) rows: 51 (51.0%).
- Bearish (sma_20 < sma_50) rows: 0 (0.0%).
- Neutral / NaN rows: 49 (49.0%).
- Validation status: WARNING.
- The primary objective – producing a reproducible, evidence-backed computation of SMA crossover signals on the QuantLab sample dataset – was met.
- The null hypothesis (H₀) cannot be accepted or rejected on this dataset alone; statistical significance testing requires a larger, out-of-sample dataset.

## Warnings

> ⚠️  First 49 row(s) have NaN SMA-50 due to insufficient warm-up data. These rows are excluded from crossover signal computation.
> ⚠️  Only 0 crossover event(s) detected. A larger dataset is recommended for statistical robustness.

## Recommendations

- RP-002: Extend study to a multi-asset dataset (> 5 symbols, > 500 rows each).
- RP-003: Apply walk-forward validation to measure out-of-sample signal persistence.
- RP-004: Add bias-detection validation to check for look-ahead and survivorship bias.
- RP-005: Parametric sweep of fast/slow window combinations (10/30, 20/50, 50/200).
- RP-006: Implement t-test or chi-square test on directional accuracy for formal H₀ rejection.

---

_Research Report generated by QuantLab Research Workspace at 2026-08-27T19:05:05.792870+00:00_

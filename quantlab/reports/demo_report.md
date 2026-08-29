# QuantLab Pipeline Run Report

> Generated: 2026-08-27T17:36:27+00:00  
> Source CSV: `/Users/jaswanth-6838/Documents/Jaswanth/quantlab-workspace/quantlab/packages/data-loader/tests/fixtures/sample_ohlcv.csv`  
> Output: `/Users/jaswanth-6838/Documents/Jaswanth/quantlab-workspace/quantlab/reports/demo_report.md`

## 1. Dataset Summary

| Metric | Value |
|--------|-------|
| Rows processed | 100 |
| Date range (start) | 2024-01-02T00:00:00 |
| Date range (end) | 2024-05-22T00:00:00 |

### Missing Values (pre-strategy)

| Column | Missing Count |
|--------|--------------|
| timestamp | 0 |
| open | 0 |
| high | 0 |
| low | 0 |
| close | 0 |
| volume | 0 |

## 2. Feature Summary

| Metric | Value |
|--------|-------|
| Feature | SimpleMovingAverage |
| Output column | `sma_20` |
| Window | 20 |
| Rows with value | 81 / 100 (81.0%) |

## 3. Execution

| Stage | Duration |
|-------|----------|
| Total pipeline | 0.3988s |

## 4. Configuration Used

| Key | Value |
|-----|-------|
| `input_csv` | `packages/data-loader/tests/fixtures/sample_ohlcv.csv` |
| `output_report` | `reports/demo_report.md` |
| `sma_window` | `20` |
| `log_level` | `INFO` |
| `environment` | `development` |

---
_QuantLab – Milestone M005_

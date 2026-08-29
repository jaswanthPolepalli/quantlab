# RP-001 – Hypothesis Document

**Program ID:** RP-001  
**Title:** Simple Moving Average Crossover Research  
**Version:** 1.0.0  
**Status:** Approved  
**Owner:** Chief Quant Officer  
**Created:** 2024-01-01  

---

## 1. Research Question

Does a Simple Moving Average (SMA) crossover signal provide statistically meaningful
predictive information on historical OHLCV price data?

---

## 2. Primary Hypothesis

A 20-period SMA / 50-period SMA crossover on daily close prices encodes directional
information that is systematically non-random with respect to subsequent price movement,
as measured on the QuantLab sample OHLCV dataset.

---

## 3. Null Hypothesis (H₀)

> The SMA-20/SMA-50 crossover signal has **no statistically meaningful relationship**
> with subsequent close-price direction.  Any observed association is attributable to
> random variation.

---

## 4. Alternative Hypothesis (H₁)

> The SMA-20/SMA-50 crossover signal carries **statistically meaningful directional
> information** that is non-random.  The proportion of correct directional signals
> exceeds what would be expected by chance.

---

## 5. Success Criteria

| Criterion | Target |
|---|---|
| SMA-20 and SMA-50 computed without error | 100 % |
| Crossover signal generated for all valid rows | 100 % |
| Evidence persisted and checksum verified | Pass |
| Validation workflow completed (PASSED or WARNING) | Pass |
| Research report generated | Pass |
| All tests pass | 100 % |
| Coverage | ≥ 95 % |

---

## 6. Failure Criteria

- Data load fails or schema validation rejects the dataset.
- SMA computation raises an exception.
- Evidence checksum verification fails.
- Validation workflow enters FAILED terminal state.
- Report generation raises an exception.
- Any test fails.
- Coverage drops below 95 %.

---

## 7. Assumptions

1. The sample OHLCV dataset is representative of the asset class being studied.
2. The `close` price column faithfully records the daily closing price without
   survivorship or look-ahead bias within each row.
3. Missing values, if any, are handled consistently by the data-loader's strategy.
4. A window of 20 and 50 periods is sufficient to differentiate short-term and
   medium-term trend.
5. Crossover signals are computed on the full historical series without reusing
   future data (i.e., the rolling window looks only backwards).

---

## 8. Threats to Validity

| Threat | Category | Mitigation |
|---|---|---|
| Small dataset (< 100 rows) may lack statistical power | Statistical | Document row count; flag in report |
| Monotone trending sample may inflate crossover frequency | Data bias | Record date range and price range |
| No out-of-sample holdout applied at this stage | Internal validity | Mark as limitation; recommend train/test split in next study |
| Git commit may not be resolvable in CI | Reproducibility | Fallback to `"unknown"` with warning |
| Platform-specific floating-point arithmetic | Reproducibility | Pin pandas / numpy versions |

---

## 9. Recommended Next Experiments

- **RP-002:** Extend to a multi-asset dataset (> 5 symbols, > 500 rows each).
- **RP-003:** Apply walk-forward validation to measure out-of-sample signal persistence.
- **RP-004:** Add bias-detection validation to check look-ahead and survivorship bias.
- **RP-005:** Parametric study – sweep fast/slow window combinations (10/30, 20/50, 50/200).

# quantlab-reporting

QuantLab M005 – Markdown report generation package.

## Responsibilities

- Accept a `ReportContext` (pipeline run metadata)
- Render a structured Markdown report to disk
- Log every stage via Kernel logger
- Publish `report.generated` / `report.failed` events via Kernel dispatcher

## Report sections

1. **Dataset Summary** – rows, date range, missing-value table
2. **Feature Summary** – feature name, column, window, coverage
3. **Execution** – total pipeline wall-clock time
4. **Configuration Used** – key/value snapshot

## Usage

```python
from kernel.events import EventDispatcher
from quantlab_reporting import MarkdownReporter, ReportContext

dispatcher = EventDispatcher()
ctx = ReportContext(
    rows_processed=100,
    date_range=("2024-01-02T00:00:00", "2024-05-15T00:00:00"),
    missing_counts={"open": 0, ...},
    feature_name="SimpleMovingAverage",
    feature_column="sma_20",
    feature_window=20,
    feature_rows_with_value=81,
    total_execution_seconds=0.45,
    configuration={"sma_window": 20},
    source_path="data/ohlcv.csv",
)
reporter = MarkdownReporter(dispatcher=dispatcher)
reporter.generate(ctx, output_path="reports/run.md")
```

## Tests

```bash
cd packages/reporting
pip install -e ".[dev]" -e "../kernel" -e "../data-loader" -e "../features"
pytest
```

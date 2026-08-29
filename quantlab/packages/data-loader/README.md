# quantlab-data-loader

QuantLab M005 – CSV ingestion package.

## Responsibilities

- Read OHLCV CSV files via `pandas`
- Validate required column schema (`timestamp`, `open`, `high`, `low`, `close`, `volume`)
- Handle missing values (ignore / drop / fill strategies)
- Log every stage via Kernel logger
- Publish `data.dataset_loaded` / `data.load_failed` events via Kernel dispatcher

## Usage

```python
from kernel.events import EventDispatcher
from quantlab_data_loader import CSVLoader

dispatcher = EventDispatcher()
loader = CSVLoader(dispatcher=dispatcher, missing_value_strategy="fill")
dataset = loader.load("data/ohlcv.csv")

print(dataset.rows)            # 100
print(dataset.date_range)      # ('2024-01-02T...', '2024-05-15T...')
print(dataset.missing_counts)  # {'timestamp': 0, 'open': 0, ...}
```

## Tests

```bash
cd packages/data-loader
pip install -e ".[dev]" -e "../kernel"
pytest
```

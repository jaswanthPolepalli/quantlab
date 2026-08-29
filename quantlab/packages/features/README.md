# quantlab-features

QuantLab M005 – Technical indicator computation package.

## Responsibilities

- Compute `SimpleMovingAverage` over the `close` column
- Configurable window (default: 20)
- Return enriched copy of the DataFrame (`sma_<window>` column appended)
- Log every stage via Kernel logger
- Publish `feature.calculated` / `feature.failed` events via Kernel dispatcher

## Usage

```python
from kernel.events import EventDispatcher
from quantlab_features import SimpleMovingAverage

dispatcher = EventDispatcher()
sma = SimpleMovingAverage(dispatcher=dispatcher, window=20)
enriched_df = sma.compute(dataset.dataframe)

print(sma.output_column)                         # "sma_20"
print(enriched_df["sma_20"].notna().sum())       # 81 (for 100-row input)
```

## Tests

```bash
cd packages/features
pip install -e ".[dev]" -e "../kernel" -e "../data-loader"
pytest
```

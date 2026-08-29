"""
quantlab_data_loader.loader
===========================
CSV ingestion component for QuantLab Milestone M005.

:class:`CSVLoader` reads an OHLCV CSV file, validates the schema, handles
missing values, logs every stage, and publishes events through the Kernel
event dispatcher.

Required columns
----------------
``timestamp``, ``open``, ``high``, ``low``, ``close``, ``volume``

Events published
----------------
* ``data.dataset_loaded``  – on success, payload = :class:`Dataset` summary dict.
* ``data.load_failed``     – on failure, payload = ``{"error": str}``.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

from kernel.events import Event, EventDispatcher
from kernel.logging import get_logger

from quantlab_data_loader.exceptions import (
    DataLoaderException,
    SchemaValidationException,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REQUIRED_COLUMNS: list[str] = ["timestamp", "open", "high", "low", "close", "volume"]

_NUMERIC_COLUMNS: list[str] = ["open", "high", "low", "close", "volume"]

# Event-type strings
EVENT_DATASET_LOADED = "data.dataset_loaded"
EVENT_LOAD_FAILED = "data.load_failed"

_SOURCE = "quantlab_data_loader.CSVLoader"

_logger = get_logger(_SOURCE)


# ---------------------------------------------------------------------------
# Dataset
# ---------------------------------------------------------------------------


@dataclass
class Dataset:
    """Container returned by :class:`CSVLoader.load`.

    Attributes
    ----------
    dataframe:
        The loaded and cleaned pandas DataFrame.
    source_path:
        Absolute path to the CSV file that was loaded.
    rows:
        Number of rows in the loaded dataframe.
    missing_counts:
        Per-column count of NaN values *before* fill/drop.
    date_range:
        ``(min_timestamp, max_timestamp)`` as ISO strings, or ``(None, None)``
        if the timestamp column could not be parsed.
    load_duration_seconds:
        Wall-clock seconds from open-file to returning the dataset.
    """

    dataframe: pd.DataFrame
    source_path: str
    rows: int
    missing_counts: dict[str, int]
    date_range: tuple[str | None, str | None]
    load_duration_seconds: float

    def summary(self) -> dict[str, Any]:
        """Return a plain-dict summary suitable for use as an event payload."""
        return {
            "source_path": self.source_path,
            "rows": self.rows,
            "missing_counts": self.missing_counts,
            "date_range": list(self.date_range),
            "load_duration_seconds": round(self.load_duration_seconds, 6),
        }


# ---------------------------------------------------------------------------
# CSVLoader
# ---------------------------------------------------------------------------


class CSVLoader:
    """Load, validate, and clean an OHLCV CSV file.

    Parameters
    ----------
    dispatcher:
        Kernel :class:`~kernel.events.EventDispatcher` used to publish
        lifecycle events.
    missing_value_strategy:
        How to handle NaN values after parsing.

        * ``"drop"``    – drop rows that contain any NaN in a required column.
        * ``"fill"``    – forward-fill then backward-fill NaN values.
        * ``"ignore"``  – leave NaN values in place (default).
    """

    def __init__(
        self,
        dispatcher: EventDispatcher,
        *,
        missing_value_strategy: str = "ignore",
    ) -> None:
        if missing_value_strategy not in {"drop", "fill", "ignore"}:
            raise ValueError(
                f"missing_value_strategy must be 'drop', 'fill', or 'ignore'; "
                f"got {missing_value_strategy!r}"
            )
        self._dispatcher = dispatcher
        self._strategy = missing_value_strategy

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def load(self, path: str | Path) -> Dataset:
        """Load the CSV at *path* and return a :class:`Dataset`.

        Parameters
        ----------
        path:
            Path to the CSV file.

        Returns
        -------
        Dataset
            Validated, cleaned dataset.

        Raises
        ------
        SchemaValidationException
            If required columns are absent.
        DataLoaderException
            For any other load/parse failure.
        """
        csv_path = Path(path).resolve()
        _logger.info("CSVLoader: starting load from '%s'", csv_path)
        start = time.perf_counter()

        try:
            dataset = self._load_internal(csv_path, start)
        except DataLoaderException as exc:
            duration = time.perf_counter() - start
            _logger.error(
                "CSVLoader: load FAILED after %.4fs – %s", duration, exc.message
            )
            self._publish_failure(str(exc))
            raise

        return dataset

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _load_internal(self, csv_path: Path, start: float) -> Dataset:
        """Core load logic – raises on any validation failure."""
        # 1. Read CSV
        _logger.debug("CSVLoader: reading CSV file '%s'", csv_path)
        try:
            df = pd.read_csv(csv_path)
        except FileNotFoundError as exc:
            raise DataLoaderException(f"File not found: {csv_path}") from exc
        except Exception as exc:
            raise DataLoaderException(f"Failed to read CSV: {exc}") from exc

        _logger.debug("CSVLoader: CSV file read – %d rows, %d columns", len(df), len(df.columns))

        # 2. Schema validation
        self._validate_schema(df)

        # 3. Record missing value counts *before* any mutation
        missing_counts = {col: int(df[col].isna().sum()) for col in REQUIRED_COLUMNS}
        total_missing = sum(missing_counts.values())
        if total_missing:
            _logger.warning(
                "CSVLoader: %d missing value(s) detected across %d column(s)",
                total_missing,
                sum(1 for v in missing_counts.values() if v > 0),
            )

        # 4. Parse numeric columns (coerce bad values to NaN)
        for col in _NUMERIC_COLUMNS:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        # 5. Parse timestamp
        try:
            df["timestamp"] = pd.to_datetime(df["timestamp"])
        except Exception:
            _logger.warning("CSVLoader: could not parse 'timestamp' column as datetime")

        # 6. Apply missing-value strategy
        df = self._apply_missing_strategy(df)

        # 7. Compute date range
        date_range = self._compute_date_range(df)

        duration = time.perf_counter() - start
        _logger.info(
            "CSVLoader: load SUCCESS – %d rows, date range %s→%s, %.4fs",
            len(df),
            date_range[0],
            date_range[1],
            duration,
        )

        dataset = Dataset(
            dataframe=df,
            source_path=str(csv_path),
            rows=len(df),
            missing_counts=missing_counts,
            date_range=date_range,
            load_duration_seconds=duration,
        )

        # 8. Publish success event
        self._publish_loaded(dataset)

        return dataset

    def _validate_schema(self, df: pd.DataFrame) -> None:
        """Raise :class:`SchemaValidationException` if required cols are absent."""
        _logger.debug("CSVLoader: validating schema against required columns %s", REQUIRED_COLUMNS)
        present = list(df.columns)
        missing = [c for c in REQUIRED_COLUMNS if c not in present]
        if missing:
            _logger.error(
                "CSVLoader: schema validation FAILED – missing columns %s", missing
            )
            raise SchemaValidationException(missing=missing, found=present)
        _logger.debug("CSVLoader: schema validation PASSED")

    def _apply_missing_strategy(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply the configured missing-value strategy to *df*."""
        if self._strategy == "drop":
            before = len(df)
            df = df.dropna(subset=REQUIRED_COLUMNS)
            dropped = before - len(df)
            if dropped:
                _logger.info("CSVLoader: dropped %d row(s) with missing values", dropped)
        elif self._strategy == "fill":
            df = df.ffill().bfill()
            _logger.debug("CSVLoader: applied forward/backward fill for missing values")
        # "ignore" – do nothing
        return df

    def _compute_date_range(
        self, df: pd.DataFrame
    ) -> tuple[str | None, str | None]:
        """Return (min_ts, max_ts) as ISO strings, or (None, None) if unavailable."""
        try:
            col = pd.to_datetime(df["timestamp"], errors="coerce")
            min_ts = col.min()
            max_ts = col.max()
            if pd.isnull(min_ts) or pd.isnull(max_ts):
                return (None, None)
            return (str(min_ts.isoformat()), str(max_ts.isoformat()))
        except Exception:
            return (None, None)

    # ------------------------------------------------------------------
    # Event helpers
    # ------------------------------------------------------------------

    def _publish_loaded(self, dataset: Dataset) -> None:
        """Publish a ``data.dataset_loaded`` event."""
        event = Event(
            event_type=EVENT_DATASET_LOADED,
            source=_SOURCE,
            payload=dataset.summary(),
        )
        self._dispatcher.publish(event)
        _logger.debug("CSVLoader: published event '%s'", EVENT_DATASET_LOADED)

    def _publish_failure(self, error_message: str) -> None:
        """Publish a ``data.load_failed`` event."""
        event = Event(
            event_type=EVENT_LOAD_FAILED,
            source=_SOURCE,
            payload={"error": error_message},
        )
        self._dispatcher.publish(event)
        _logger.debug("CSVLoader: published event '%s'", EVENT_LOAD_FAILED)

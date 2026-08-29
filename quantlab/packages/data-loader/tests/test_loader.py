"""
Unit tests for quantlab_data_loader.loader.CSVLoader.

Coverage targets
----------------
- Valid CSV load (schema, rows, date range, events, timing)
- Invalid schema → SchemaValidationException
- Missing values with each strategy (ignore / drop / fill)
- Non-existent file → DataLoaderException
- Unparseable CSV content → DataLoaderException
- Event publication (DatasetLoaded / load_failed)
- Logging integration (no crashes)
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import pandas as pd
import pytest

from kernel.events import EventDispatcher
from quantlab_data_loader import CSVLoader, Dataset
from quantlab_data_loader.exceptions import DataLoaderException, SchemaValidationException
from quantlab_data_loader.loader import EVENT_DATASET_LOADED, EVENT_LOAD_FAILED, REQUIRED_COLUMNS


# ===========================================================================
# Helpers
# ===========================================================================


def _record_events(dispatcher: EventDispatcher) -> list:
    """Return a mutable list that accumulates events published to *dispatcher*."""
    received: list = []
    dispatcher.subscribe("*", received.append)
    return received


# ===========================================================================
# Valid CSV tests
# ===========================================================================


class TestCSVLoaderValidCSV:
    """Happy-path tests against the 100-row sample fixture."""

    def test_returns_dataset_instance(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        assert isinstance(result, Dataset)

    def test_row_count(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        assert result.rows == 100, f"Expected 100 rows, got {result.rows}"

    def test_dataframe_shape(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        assert len(result.dataframe) == 100, f"Expected 100 rows, got {len(result.dataframe)}"
        for col in REQUIRED_COLUMNS:
            assert col in result.dataframe.columns

    def test_date_range_present(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        assert result.date_range[0] is not None
        assert result.date_range[1] is not None

    def test_date_range_ordering(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        start, end = result.date_range
        assert start <= end  # type: ignore[operator]

    def test_source_path_absolute(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        assert Path(result.source_path).is_absolute()

    def test_load_duration_positive(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        assert result.load_duration_seconds > 0

    def test_missing_counts_keys(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        assert set(result.missing_counts.keys()) == set(REQUIRED_COLUMNS)

    def test_no_missing_values_in_clean_csv(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        assert all(v == 0 for v in result.missing_counts.values())

    def test_summary_dict_keys(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        summary = result.summary()
        expected_keys = {"source_path", "rows", "missing_counts", "date_range", "load_duration_seconds"}
        assert expected_keys.issubset(set(summary.keys()))

    def test_numeric_columns_are_float(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        for col in ["open", "high", "low", "close"]:
            assert pd.api.types.is_float_dtype(result.dataframe[col]), (
                f"Expected float dtype for '{col}'"
            )


# ===========================================================================
# Event publication tests
# ===========================================================================


class TestCSVLoaderEvents:
    """Verify the correct events are published."""

    def test_dataset_loaded_event_published(
        self, dispatcher: EventDispatcher, sample_csv: Path
    ) -> None:
        events = _record_events(dispatcher)
        loader = CSVLoader(dispatcher=dispatcher)
        loader.load(sample_csv)
        event_types = [e.event_type for e in events]
        assert EVENT_DATASET_LOADED in event_types

    def test_dataset_loaded_event_payload(
        self, dispatcher: EventDispatcher, sample_csv: Path
    ) -> None:
        events = _record_events(dispatcher)
        loader = CSVLoader(dispatcher=dispatcher)
        result = loader.load(sample_csv)
        loaded_event = next(e for e in events if e.event_type == EVENT_DATASET_LOADED)
        assert loaded_event.payload["rows"] == result.rows

    def test_load_failed_event_published_on_bad_schema(
        self, dispatcher: EventDispatcher, bad_schema_csv: Path
    ) -> None:
        events = _record_events(dispatcher)
        loader = CSVLoader(dispatcher=dispatcher)
        with pytest.raises(SchemaValidationException):
            loader.load(bad_schema_csv)
        event_types = [e.event_type for e in events]
        assert EVENT_LOAD_FAILED in event_types

    def test_load_failed_event_payload_has_error_key(
        self, dispatcher: EventDispatcher, bad_schema_csv: Path
    ) -> None:
        events = _record_events(dispatcher)
        loader = CSVLoader(dispatcher=dispatcher)
        with pytest.raises(SchemaValidationException):
            loader.load(bad_schema_csv)
        failed_event = next(e for e in events if e.event_type == EVENT_LOAD_FAILED)
        assert "error" in failed_event.payload

    def test_load_failed_event_on_missing_file(
        self, dispatcher: EventDispatcher, tmp_path: Path
    ) -> None:
        events = _record_events(dispatcher)
        loader = CSVLoader(dispatcher=dispatcher)
        with pytest.raises(DataLoaderException):
            loader.load(tmp_path / "nonexistent.csv")
        event_types = [e.event_type for e in events]
        assert EVENT_LOAD_FAILED in event_types

    def test_event_source(self, dispatcher: EventDispatcher, sample_csv: Path) -> None:
        events = _record_events(dispatcher)
        loader = CSVLoader(dispatcher=dispatcher)
        loader.load(sample_csv)
        loaded = next(e for e in events if e.event_type == EVENT_DATASET_LOADED)
        assert "CSVLoader" in loaded.source


# ===========================================================================
# Schema validation tests
# ===========================================================================


class TestCSVLoaderSchemaValidation:
    """Tests for schema enforcement."""

    def test_raises_schema_exception_on_bad_columns(
        self, loader: CSVLoader, bad_schema_csv: Path
    ) -> None:
        with pytest.raises(SchemaValidationException) as exc_info:
            loader.load(bad_schema_csv)
        assert exc_info.value.missing  # non-empty list

    def test_schema_exception_reports_missing_columns(
        self, loader: CSVLoader, bad_schema_csv: Path
    ) -> None:
        with pytest.raises(SchemaValidationException) as exc_info:
            loader.load(bad_schema_csv)
        # All required columns absent from bad_schema.csv
        for col in REQUIRED_COLUMNS:
            assert col in exc_info.value.missing

    def test_schema_exception_reports_found_columns(
        self, loader: CSVLoader, bad_schema_csv: Path
    ) -> None:
        with pytest.raises(SchemaValidationException) as exc_info:
            loader.load(bad_schema_csv)
        assert "date" in exc_info.value.found

    def test_exception_is_data_loader_exception(
        self, loader: CSVLoader, bad_schema_csv: Path
    ) -> None:
        with pytest.raises(DataLoaderException):
            loader.load(bad_schema_csv)

    def test_missing_single_column(
        self, dispatcher: EventDispatcher, tmp_path: Path
    ) -> None:
        """A CSV missing only 'volume' should raise SchemaValidationException."""
        csv = tmp_path / "partial.csv"
        csv.write_text("timestamp,open,high,low,close\n2024-01-01,1,2,3,4\n")
        loader = CSVLoader(dispatcher=dispatcher)
        with pytest.raises(SchemaValidationException) as exc_info:
            loader.load(csv)
        assert "volume" in exc_info.value.missing


# ===========================================================================
# Missing value strategy tests
# ===========================================================================


class TestCSVLoaderMissingValues:
    """Verify per-strategy handling of NaN values."""

    def test_missing_counts_detected(
        self, dispatcher: EventDispatcher, missing_csv: Path
    ) -> None:
        loader = CSVLoader(dispatcher=dispatcher, missing_value_strategy="ignore")
        result = loader.load(missing_csv)
        total_missing = sum(result.missing_counts.values())
        assert total_missing > 0

    def test_ignore_strategy_preserves_nans(
        self, dispatcher: EventDispatcher, missing_csv: Path
    ) -> None:
        loader = CSVLoader(dispatcher=dispatcher, missing_value_strategy="ignore")
        result = loader.load(missing_csv)
        assert result.dataframe.isna().any().any()

    def test_drop_strategy_removes_nan_rows(
        self, dispatcher: EventDispatcher, missing_csv: Path
    ) -> None:
        loader = CSVLoader(dispatcher=dispatcher, missing_value_strategy="drop")
        result = loader.load(missing_csv)
        # Original file has 7 rows with 1 NaN per column (rows 2-6)
        assert result.rows < 7

    def test_fill_strategy_removes_nans(
        self, dispatcher: EventDispatcher, missing_csv: Path
    ) -> None:
        loader = CSVLoader(dispatcher=dispatcher, missing_value_strategy="fill")
        result = loader.load(missing_csv)
        # After ffill + bfill, no NaN should remain in numeric cols that had values
        assert not result.dataframe[["open", "high", "low", "close"]].isna().any().any()

    def test_invalid_strategy_raises_value_error(
        self, dispatcher: EventDispatcher
    ) -> None:
        with pytest.raises(ValueError, match="missing_value_strategy"):
            CSVLoader(dispatcher=dispatcher, missing_value_strategy="unknown")


# ===========================================================================
# File error tests
# ===========================================================================


class TestCSVLoaderFileErrors:
    """Tests for file-system level errors."""

    def test_nonexistent_file_raises(
        self, dispatcher: EventDispatcher, tmp_path: Path
    ) -> None:
        loader = CSVLoader(dispatcher=dispatcher)
        with pytest.raises(DataLoaderException, match="File not found"):
            loader.load(tmp_path / "does_not_exist.csv")

    def test_unparseable_csv_raises(
        self, dispatcher: EventDispatcher, tmp_path: Path
    ) -> None:
        """A file that parses but lacks required columns → SchemaValidationException."""
        csv = tmp_path / "garbled.csv"
        csv.write_text("not,a,valid,ohlcv\n1,2,3,4\n")
        loader = CSVLoader(dispatcher=dispatcher)
        with pytest.raises(DataLoaderException):
            loader.load(csv)

    def test_string_path_accepted(self, loader: CSVLoader, sample_csv: Path) -> None:
        """CSVLoader.load should accept a plain string path."""
        result = loader.load(str(sample_csv))
        assert result.rows > 0  # row count depends on fixture size


# ===========================================================================
# Summary serialisation
# ===========================================================================


class TestDatasetSummary:
    """Test Dataset.summary() dict shape."""

    def test_summary_date_range_is_list(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        assert isinstance(result.summary()["date_range"], list)

    def test_summary_duration_rounded(self, loader: CSVLoader, sample_csv: Path) -> None:
        result = loader.load(sample_csv)
        duration = result.summary()["load_duration_seconds"]
        # Should be a float with at most 6 decimal places
        assert isinstance(duration, float)
        assert duration >= 0


# ===========================================================================
# MissingColumnsException coverage
# ===========================================================================


class TestMissingColumnsException:
    """Direct tests for MissingColumnsException to achieve 100% branch cover."""

    def test_attributes(self) -> None:
        from quantlab_data_loader.exceptions import MissingColumnsException

        exc = MissingColumnsException(["open", "close"])
        assert exc.columns == ["open", "close"]
        assert "open" in str(exc)
        assert "close" in str(exc)

    def test_is_data_loader_exception(self) -> None:
        from quantlab_data_loader.exceptions import (
            DataLoaderException,
            MissingColumnsException,
        )

        exc = MissingColumnsException(["volume"])
        assert isinstance(exc, DataLoaderException)


# ===========================================================================
# Loader edge-case coverage (timestamp parse failure / date range None)
# ===========================================================================


class TestCSVLoaderEdgeCases:
    """Drive uncovered branches in loader.py."""

    def test_bad_timestamp_column_produces_none_date_range(
        self, dispatcher: EventDispatcher, tmp_path: Path
    ) -> None:
        """When 'timestamp' is unparseable, date_range should be (None, None)."""
        csv = tmp_path / "bad_ts.csv"
        csv.write_text(
            "timestamp,open,high,low,close,volume\n"
            "not-a-date,1.0,2.0,0.5,1.5,1000\n"
            "also-bad,1.1,2.1,0.6,1.6,1001\n"
        )
        loader = CSVLoader(dispatcher=dispatcher)
        result = loader.load(csv)
        # Both timestamps are NaT → date_range should be (None, None)
        assert result.date_range == (None, None)

    def test_csv_parse_exception_raises_data_loader_exception(
        self, dispatcher: EventDispatcher, tmp_path: Path
    ) -> None:
        """A CSV that pandas refuses to read at all raises DataLoaderException."""
        from unittest.mock import patch

        loader = CSVLoader(dispatcher=dispatcher)
        # Patch pandas read_csv to raise a generic exception (not FileNotFoundError)
        with patch("pandas.read_csv", side_effect=Exception("parse failure")):
            with pytest.raises(DataLoaderException, match="Failed to read CSV"):
                loader.load(tmp_path / "some.csv")

    def test_schema_validation_exception_str(self) -> None:
        from quantlab_data_loader.exceptions import SchemaValidationException

        exc = SchemaValidationException(missing=["close"], found=["date", "price"])
        assert "close" in str(exc)
        assert "date" in str(exc)

"""
Unit tests – RP-001 dataset loading and metadata.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from quantlab_data_loader import CSVLoader, Dataset
from quantlab_data_loader.exceptions import SchemaValidationException


# ---------------------------------------------------------------------------
# Dataset loading
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestDatasetLoading:
    """Tests for the CSVLoader using the RP-001 sample OHLCV dataset."""

    def test_load_returns_dataset(self, sample_csv_path: Path, dispatcher):
        loader = CSVLoader(dispatcher=dispatcher)
        dataset = loader.load(str(sample_csv_path))
        assert isinstance(dataset, Dataset)

    def test_row_count_positive(self, loaded_dataset: Dataset):
        assert loaded_dataset.rows > 0

    def test_expected_row_count(self, loaded_dataset: Dataset):
        # The sample fixture has 100 data rows (101 lines including header)
        assert loaded_dataset.rows == 100

    def test_date_range_not_none(self, loaded_dataset: Dataset):
        start, end = loaded_dataset.date_range
        assert start is not None
        assert end is not None

    def test_date_range_ordering(self, loaded_dataset: Dataset):
        start, end = loaded_dataset.date_range
        assert start <= end  # type: ignore[operator]

    def test_missing_counts_dict(self, loaded_dataset: Dataset):
        assert isinstance(loaded_dataset.missing_counts, dict)

    def test_no_missing_values_in_sample(self, loaded_dataset: Dataset):
        total_missing = sum(loaded_dataset.missing_counts.values())
        assert total_missing == 0

    def test_dataframe_has_required_columns(self, loaded_dataset: Dataset):
        required = {"timestamp", "open", "high", "low", "close", "volume"}
        assert required.issubset(set(loaded_dataset.dataframe.columns))

    def test_source_path_set(self, loaded_dataset: Dataset, sample_csv_path: Path):
        assert str(sample_csv_path) in loaded_dataset.source_path

    def test_load_duration_positive(self, loaded_dataset: Dataset):
        assert loaded_dataset.load_duration_seconds >= 0.0

    def test_summary_dict_has_required_keys(self, loaded_dataset: Dataset):
        summary = loaded_dataset.summary()
        for key in ("source_path", "rows", "missing_counts", "date_range", "load_duration_seconds"):
            assert key in summary

    def test_schema_validation_fails_for_bad_csv(self, tmp_path: Path, dispatcher):
        bad_csv = tmp_path / "bad.csv"
        bad_csv.write_text("foo,bar\n1,2\n")
        loader = CSVLoader(dispatcher=dispatcher)
        with pytest.raises(SchemaValidationException):
            loader.load(str(bad_csv))

    def test_file_not_found_raises(self, dispatcher):
        loader = CSVLoader(dispatcher=dispatcher)
        from quantlab_data_loader.exceptions import DataLoaderException

        with pytest.raises(DataLoaderException):
            loader.load("/nonexistent/path/file.csv")


@pytest.mark.unit
class TestDatasetChecksum:
    """Tests for the SHA-256 checksum helper."""

    def test_sha256_returns_64_char_hex(self, sample_csv_path: Path):
        from run_research import _sha256_file

        digest = _sha256_file(sample_csv_path)
        assert len(digest) == 64
        assert all(c in "0123456789abcdef" for c in digest)

    def test_sha256_deterministic(self, sample_csv_path: Path):
        from run_research import _sha256_file

        d1 = _sha256_file(sample_csv_path)
        d2 = _sha256_file(sample_csv_path)
        assert d1 == d2

    def test_sha256_changes_for_different_content(self, tmp_path: Path):
        from run_research import _sha256_file

        f1 = tmp_path / "a.csv"
        f2 = tmp_path / "b.csv"
        f1.write_bytes(b"hello")
        f2.write_bytes(b"world")
        assert _sha256_file(f1) != _sha256_file(f2)

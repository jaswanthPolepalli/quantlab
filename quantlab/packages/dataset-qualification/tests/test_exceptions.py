"""Unit tests for domain exceptions."""

from __future__ import annotations

import pytest

from quantlab_dataset_qualification.exceptions import (
    DatasetQualificationException,
    InsufficientDataException,
    MissingRequiredColumnsException,
    QualificationConfigurationException,
)


@pytest.mark.unit
class TestExceptions:
    def test_base_exception(self):
        exc = DatasetQualificationException("something went wrong")
        assert exc.message == "something went wrong"
        assert "something went wrong" in str(exc)
        assert "DatasetQualificationException" in repr(exc)

    def test_configuration_exception(self):
        exc = QualificationConfigurationException("bad config")
        assert isinstance(exc, DatasetQualificationException)
        assert exc.message == "bad config"

    def test_insufficient_data_exception(self):
        exc = InsufficientDataException("too few rows")
        assert isinstance(exc, DatasetQualificationException)

    def test_missing_required_columns(self):
        exc = MissingRequiredColumnsException(["close", "volume"])
        assert isinstance(exc, DatasetQualificationException)
        assert exc.missing == ["close", "volume"]
        assert "close" in exc.message
        assert "volume" in exc.message

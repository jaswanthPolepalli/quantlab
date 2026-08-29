"""Tests verifying the public package API surface."""

from __future__ import annotations

import pytest


@pytest.mark.unit
class TestPublicAPI:
    def test_all_exports_importable(self):
        from quantlab_dataset_qualification import (  # noqa: F401
            CheckResult,
            DatasetQualificationException,
            DatasetQualifier,
            DatasetStatistics,
            InsufficientDataException,
            MissingRequiredColumnsException,
            QualificationConfig,
            QualificationReport,
            QualificationStatus,
            __version__,
        )

    def test_version_string(self):
        from quantlab_dataset_qualification import __version__

        assert isinstance(__version__, str)
        parts = __version__.split(".")
        assert len(parts) == 3

    def test_all_list_complete(self):
        import quantlab_dataset_qualification as pkg

        expected = {
            "DatasetQualifier",
            "QualificationConfig",
            "QualificationReport",
            "QualificationStatus",
            "CheckResult",
            "DatasetStatistics",
            "DatasetQualificationException",
            "QualificationConfigurationException",
            "InsufficientDataException",
            "MissingRequiredColumnsException",
            "__version__",
        }
        assert expected.issubset(set(pkg.__all__))

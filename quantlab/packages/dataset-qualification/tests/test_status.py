"""Unit tests for QualificationStatus."""

from __future__ import annotations

import pytest

from quantlab_dataset_qualification.status import QualificationStatus


@pytest.mark.unit
class TestQualificationStatus:
    def test_values(self):
        assert QualificationStatus.PASS.value == "PASS"
        assert QualificationStatus.WARNING.value == "WARNING"
        assert QualificationStatus.FAIL.value == "FAIL"

    def test_str(self):
        assert str(QualificationStatus.PASS) == "PASS"
        assert str(QualificationStatus.WARNING) == "WARNING"
        assert str(QualificationStatus.FAIL) == "FAIL"

    def test_enum_membership(self):
        assert QualificationStatus("PASS") == QualificationStatus.PASS
        assert QualificationStatus("WARNING") == QualificationStatus.WARNING
        assert QualificationStatus("FAIL") == QualificationStatus.FAIL

    def test_all_three_members(self):
        members = list(QualificationStatus)
        assert len(members) == 3

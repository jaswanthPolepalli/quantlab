"""
Tests for quantlab_evidence.metadata.
"""

from __future__ import annotations

import platform
import sys

import pytest

from quantlab_evidence.metadata import EnvironmentSnapshot


class TestEnvironmentSnapshot:
    def test_defaults_populated(self):
        snap = EnvironmentSnapshot()
        assert snap.python_version  # non-empty
        assert snap.platform
        assert snap.hostname

    def test_capture_class_method(self):
        snap = EnvironmentSnapshot.capture(custom_key="custom_value")
        assert snap.extra["custom_key"] == "custom_value"

    def test_capture_no_extra(self):
        snap = EnvironmentSnapshot.capture()
        assert snap.extra == {}

    def test_to_dict(self):
        snap = EnvironmentSnapshot(python_version="3.13", platform="darwin", hostname="host1")
        d = snap.to_dict()
        assert d["python_version"] == "3.13"
        assert d["platform"] == "darwin"
        assert d["hostname"] == "host1"
        assert "extra" in d

    def test_from_dict_roundtrip(self):
        snap = EnvironmentSnapshot.capture(flag=True)
        restored = EnvironmentSnapshot.from_dict(snap.to_dict())
        assert restored.python_version == snap.python_version
        assert restored.platform == snap.platform
        assert restored.hostname == snap.hostname
        assert restored.extra == snap.extra

    def test_from_dict_empty(self):
        snap = EnvironmentSnapshot.from_dict({})
        # Should still populate from system defaults
        assert snap.python_version  # non-empty

    def test_frozen(self):
        snap = EnvironmentSnapshot()
        with pytest.raises(Exception):
            snap.python_version = "mutated"  # type: ignore[misc]

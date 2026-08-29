"""Tests for quantlab_knowledge.confidence."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from quantlab_knowledge.confidence import ConfidenceEntry, ConfidenceHistory
from quantlab_knowledge.exceptions import ConfidenceError


class TestConfidenceEntry:
    def test_valid_entry(self):
        entry = ConfidenceEntry(value=0.8, reason="Good evidence.")
        assert entry.value == 0.8
        assert entry.reason == "Good evidence."

    def test_boundary_values(self):
        low = ConfidenceEntry(value=0.0, reason="zero")
        high = ConfidenceEntry(value=1.0, reason="perfect")
        assert low.value == 0.0
        assert high.value == 1.0

    def test_invalid_low_value(self):
        with pytest.raises(Exception):
            ConfidenceEntry(value=-0.1, reason="bad")

    def test_invalid_high_value(self):
        with pytest.raises(Exception):
            ConfidenceEntry(value=1.1, reason="bad")

    def test_immutable(self):
        entry = ConfidenceEntry(value=0.5, reason="test")
        with pytest.raises(Exception):
            entry.value = 0.9  # type: ignore[misc]

    def test_utc_timestamp(self):
        entry = ConfidenceEntry(value=0.5, reason="test")
        assert entry.recorded_at.tzinfo is not None

    def test_naive_timestamp_rejected(self):
        with pytest.raises(Exception):
            ConfidenceEntry(value=0.5, reason="x", recorded_at=datetime(2024, 1, 1))

    def test_evidence_id_optional(self):
        entry = ConfidenceEntry(value=0.5, reason="x", evidence_id="ev-001")
        assert entry.evidence_id == "ev-001"

    def test_to_dict(self):
        ts = datetime.now(tz=UTC)
        entry = ConfidenceEntry(value=0.7, reason="review", evidence_id="ev-1", recorded_at=ts)
        d = entry.to_dict()
        assert d["value"] == 0.7
        assert d["reason"] == "review"
        assert d["evidence_id"] == "ev-1"
        assert "recorded_at" in d


class TestConfidenceHistory:
    def test_empty_history(self):
        h = ConfidenceHistory()
        assert h.current_confidence == 0.0
        assert len(h) == 0

    def test_add_entry_returns_new_instance(self):
        h = ConfidenceHistory()
        h2 = h.add_entry(0.5, "first")
        assert h is not h2
        assert len(h) == 0
        assert len(h2) == 1

    def test_append_only(self):
        h = ConfidenceHistory()
        h2 = h.add_entry(0.3, "low")
        h3 = h2.add_entry(0.7, "improved")
        assert len(h3) == 2
        assert h3.entries[0].value == 0.3
        assert h3.entries[1].value == 0.7

    def test_current_confidence_reflects_last_entry(self):
        h = ConfidenceHistory()
        h = h.add_entry(0.3, "first")
        h = h.add_entry(0.7, "updated")
        assert h.current_confidence == 0.7

    def test_invalid_value_raises(self):
        h = ConfidenceHistory()
        with pytest.raises(ConfidenceError):
            h.add_entry(1.5, "bad")

    def test_invalid_low_value_raises(self):
        h = ConfidenceHistory()
        with pytest.raises(ConfidenceError):
            h.add_entry(-0.1, "bad")

    def test_evidence_id_forwarded(self):
        h = ConfidenceHistory()
        h = h.add_entry(0.6, "with evidence", evidence_id="ev-100")
        assert h.entries[0].evidence_id == "ev-100"

    def test_custom_recorded_at(self):
        ts = datetime(2024, 6, 1, tzinfo=UTC)
        h = ConfidenceHistory()
        h = h.add_entry(0.5, "custom", recorded_at=ts)
        assert h.entries[0].recorded_at == ts

    def test_immutable(self):
        h = ConfidenceHistory()
        with pytest.raises(Exception):
            h.entries = ()  # type: ignore[misc]

    def test_to_list(self):
        h = ConfidenceHistory()
        h = h.add_entry(0.4, "a")
        h = h.add_entry(0.6, "b")
        lst = h.to_list()
        assert len(lst) == 2
        assert lst[0]["value"] == 0.4

    def test_repr(self):
        h = ConfidenceHistory()
        h = h.add_entry(0.5, "x")
        assert "ConfidenceHistory" in repr(h)
        assert "0.500" in repr(h)

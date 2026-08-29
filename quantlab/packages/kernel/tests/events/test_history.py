"""Tests for kernel.events.history – EventHistory."""

from __future__ import annotations

import pytest

from kernel.events.base import Event
from kernel.events.history import EventHistory


def make_event(event_type: str = "system.startup", source: str = "kernel") -> Event:
    return Event(event_type=event_type, source=source)


class TestEventHistory:
    def test_empty_history_last_returns_none(self) -> None:
        h = EventHistory()
        assert h.last() is None

    def test_last_returns_most_recent(self) -> None:
        h = EventHistory()
        e1 = make_event("system.startup")
        e2 = make_event("system.shutdown")
        h.append(e1)
        h.append(e2)
        assert h.last() is e2

    def test_all_returns_chronological_order(self) -> None:
        h = EventHistory()
        e1 = make_event("system.startup")
        e2 = make_event("system.shutdown")
        h.append(e1)
        h.append(e2)
        all_events = h.all()
        assert all_events[0] is e1
        assert all_events[1] is e2

    def test_max_size_evicts_oldest(self) -> None:
        h = EventHistory(max_size=2)
        e1 = make_event("system.startup")
        e2 = make_event("system.shutdown")
        e3 = make_event("system.restart")
        h.append(e1)
        h.append(e2)
        h.append(e3)
        all_events = h.all()
        assert len(all_events) == 2
        assert e1 not in all_events  # oldest evicted
        assert e3 in all_events

    def test_len_reflects_count(self) -> None:
        h = EventHistory()
        assert len(h) == 0
        h.append(make_event())
        assert len(h) == 1

    def test_clear_removes_all(self) -> None:
        h = EventHistory()
        h.append(make_event())
        h.clear()
        assert len(h) == 0
        assert h.last() is None

    def test_filter_returns_matching(self) -> None:
        h = EventHistory()
        e1 = make_event("system.startup")
        e2 = make_event("domain.order.created")
        h.append(e1)
        h.append(e2)
        result = h.filter(lambda e: e.event_type.startswith("system"))
        assert result == [e1]

    def test_filter_empty_result(self) -> None:
        h = EventHistory()
        h.append(make_event("system.startup"))
        result = h.filter(lambda e: e.event_type.startswith("domain"))
        assert result == []

    def test_max_size_property(self) -> None:
        h = EventHistory(max_size=50)
        assert h.max_size == 50

    def test_invalid_max_size_raises(self) -> None:
        with pytest.raises(ValueError):
            EventHistory(max_size=0)

    def test_repr_contains_relevant_info(self) -> None:
        h = EventHistory(max_size=100)
        r = repr(h)
        assert "100" in r
        assert "EventHistory" in r

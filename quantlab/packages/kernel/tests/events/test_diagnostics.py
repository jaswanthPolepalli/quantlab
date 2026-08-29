"""Tests for kernel.events.diagnostics – EventDiagnostics."""

from __future__ import annotations

from kernel.events.diagnostics import DiagnosticsSnapshot, EventDiagnostics


class TestEventDiagnostics:
    def test_initial_state(self) -> None:
        d = EventDiagnostics()
        assert d.published_count == 0
        assert d.dispatch_failures == 0
        assert d.average_dispatch_time_ns == 0.0

    def test_record_published_increments_count(self) -> None:
        d = EventDiagnostics()
        d.record_published()
        d.record_published()
        assert d.published_count == 2

    def test_record_failure_increments_count(self) -> None:
        d = EventDiagnostics()
        d.record_failure()
        assert d.dispatch_failures == 1

    def test_record_dispatch_time_updates_average(self) -> None:
        d = EventDiagnostics()
        d.record_dispatch_time(100)
        d.record_dispatch_time(300)
        assert d.average_dispatch_time_ns == 200.0

    def test_average_zero_with_no_dispatches(self) -> None:
        d = EventDiagnostics()
        assert d.average_dispatch_time_ns == 0.0

    def test_snapshot_returns_diagnostics_snapshot(self) -> None:
        d = EventDiagnostics()
        d.record_published()
        d.record_failure()
        d.record_dispatch_time(500)
        snap = d.snapshot(
            subscriber_count=3,
            registered_event_types={"system.*", "domain.order"},
        )
        assert isinstance(snap, DiagnosticsSnapshot)
        assert snap.subscriber_count == 3
        assert snap.published_count == 1
        assert snap.dispatch_failures == 1
        assert snap.average_dispatch_time_ns == 500.0
        assert "system.*" in snap.registered_event_types
        assert "domain.order" in snap.registered_event_types

    def test_snapshot_event_types_is_independent_copy(self) -> None:
        d = EventDiagnostics()
        types = {"system.*"}
        snap = d.snapshot(subscriber_count=0, registered_event_types=types)
        types.add("domain.*")  # mutate original
        assert "domain.*" not in snap.registered_event_types


class TestDiagnosticsSnapshot:
    def test_default_snapshot(self) -> None:
        snap = DiagnosticsSnapshot()
        assert snap.subscriber_count == 0
        assert snap.published_count == 0
        assert snap.dispatch_failures == 0
        assert snap.average_dispatch_time_ns == 0.0
        assert snap.registered_event_types == set()

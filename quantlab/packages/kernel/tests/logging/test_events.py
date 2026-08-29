"""Tests for kernel.logging.events."""

from __future__ import annotations

from datetime import datetime

from kernel.logging.events import (
    AuditEvent,
    EventCategory,
    EventSink,
    ResearchEvent,
    SecurityEvent,
    StructuredEvent,
    clear_sinks,
    emit_event,
    register_sink,
    unregister_sink,
)


class CaptureSink(EventSink):
    def __init__(self) -> None:
        self.received: list[StructuredEvent] = []

    def emit(self, event: StructuredEvent) -> None:
        self.received.append(event)


class RaisingSink(EventSink):
    def emit(self, event: StructuredEvent) -> None:
        raise RuntimeError("sink failure")


class TestStructuredEvent:
    def test_to_dict_contains_required_fields(self) -> None:
        event = StructuredEvent(
            category=EventCategory.SYSTEM,
            event_type="test.event",
            message="test",
        )
        d = event.to_dict()
        assert d["category"] == "system"
        assert d["event_type"] == "test.event"
        assert d["message"] == "test"
        assert "timestamp" in d

    def test_timestamp_is_utc(self) -> None:
        event = StructuredEvent(
            category=EventCategory.SYSTEM,
            event_type="ts.test",
            message="ts",
        )
        # Should parse as ISO format with timezone info.
        dt = datetime.fromisoformat(event.to_dict()["timestamp"])
        assert dt.tzinfo is not None

    def test_correlation_id_in_dict(self) -> None:
        event = StructuredEvent(
            category=EventCategory.SYSTEM,
            event_type="cid.test",
            message="m",
            correlation_id="cid-1",
        )
        assert event.to_dict()["correlation_id"] == "cid-1"

    def test_metadata_in_dict(self) -> None:
        event = StructuredEvent(
            category=EventCategory.SYSTEM,
            event_type="meta.test",
            message="m",
            metadata={"k": "v"},
        )
        assert event.to_dict()["metadata"]["k"] == "v"


class TestAuditEvent:
    def test_category_set_to_audit(self) -> None:
        event = AuditEvent(
            category=EventCategory.SYSTEM,  # should be overridden
            event_type="audit.test",
            message="m",
            action="read",
            resource="config",
        )
        assert event.category == EventCategory.AUDIT

    def test_default_outcome_is_success(self) -> None:
        event = AuditEvent(
            category=EventCategory.AUDIT,
            event_type="audit.test",
            message="m",
        )
        assert event.outcome == "success"


class TestSecurityEvent:
    def test_category_set_to_security(self) -> None:
        event = SecurityEvent(
            category=EventCategory.SYSTEM,
            event_type="sec.test",
            message="m",
        )
        assert event.category == EventCategory.SECURITY

    def test_severity_field(self) -> None:
        event = SecurityEvent(
            category=EventCategory.SECURITY,
            event_type="sec.test",
            message="m",
            severity="high",
        )
        assert event.severity == "high"


class TestResearchEvent:
    def test_category_set_to_research(self) -> None:
        event = ResearchEvent(
            category=EventCategory.SYSTEM,
            event_type="res.test",
            message="m",
            experiment_id="exp-1",
        )
        assert event.category == EventCategory.RESEARCH

    def test_experiment_id_stored(self) -> None:
        event = ResearchEvent(
            category=EventCategory.RESEARCH,
            event_type="res.test",
            message="m",
            experiment_id="exp-42",
        )
        assert event.experiment_id == "exp-42"


class TestSinkRegistry:
    def setup_method(self) -> None:
        clear_sinks()

    def teardown_method(self) -> None:
        clear_sinks()

    def test_register_and_emit(self) -> None:
        sink = CaptureSink()
        register_sink(sink)
        event = StructuredEvent(
            category=EventCategory.SYSTEM,
            event_type="test",
            message="hello",
        )
        emit_event(event)
        assert len(sink.received) == 1
        assert sink.received[0] is event

    def test_multiple_sinks_receive_event(self) -> None:
        s1, s2 = CaptureSink(), CaptureSink()
        register_sink(s1)
        register_sink(s2)
        event = StructuredEvent(category=EventCategory.SYSTEM, event_type="multi", message="m")
        emit_event(event)
        assert len(s1.received) == 1
        assert len(s2.received) == 1

    def test_unregister_sink(self) -> None:
        sink = CaptureSink()
        register_sink(sink)
        unregister_sink(sink)
        emit_event(StructuredEvent(category=EventCategory.SYSTEM, event_type="e", message="m"))
        assert len(sink.received) == 0

    def test_unregister_nonexistent_is_noop(self) -> None:
        sink = CaptureSink()
        unregister_sink(sink)  # should not raise

    def test_failing_sink_does_not_block_others(self) -> None:
        bad = RaisingSink()
        good = CaptureSink()
        register_sink(bad)
        register_sink(good)
        event = StructuredEvent(category=EventCategory.SYSTEM, event_type="e", message="m")
        emit_event(event)  # must not raise
        assert len(good.received) == 1

    def test_clear_sinks(self) -> None:
        register_sink(CaptureSink())
        register_sink(CaptureSink())
        clear_sinks()
        # No sinks should receive events.
        sink = CaptureSink()
        register_sink(sink)
        clear_sinks()
        emit_event(StructuredEvent(category=EventCategory.SYSTEM, event_type="e", message="m"))

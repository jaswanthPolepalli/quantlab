"""Tests for kernel.events.base – Event model."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

import pytest

from kernel.events.base import Event, EventCategory

# ---------------------------------------------------------------------------
# Construction & defaults
# ---------------------------------------------------------------------------


class TestEventConstruction:
    def test_minimal_required_fields(self) -> None:
        event = Event(event_type="system.startup", source="kernel")
        assert event.event_type == "system.startup"
        assert event.source == "kernel"
        assert event.version == "1.0.0"
        assert event.payload is None
        assert event.metadata == {}
        assert event.causation_id is None

    def test_auto_generated_event_id_is_uuid(self) -> None:
        event = Event(event_type="system.startup", source="kernel")
        parsed = uuid.UUID(event.event_id)
        assert str(parsed) == event.event_id

    def test_auto_generated_correlation_id_is_uuid(self) -> None:
        event = Event(event_type="system.startup", source="kernel")
        parsed = uuid.UUID(event.correlation_id)
        assert str(parsed) == event.correlation_id

    def test_timestamp_defaults_to_utc_now(self) -> None:
        before = datetime.now(tz=UTC)
        event = Event(event_type="system.startup", source="kernel")
        after = datetime.now(tz=UTC)
        assert before <= event.timestamp <= after

    def test_explicit_fields_accepted(self) -> None:
        ts = datetime(2024, 1, 15, 12, 0, 0, tzinfo=UTC)
        event = Event(
            event_type="domain.order.created",
            source="order-service",
            timestamp=ts,
            version="2.0.0",
            correlation_id="corr-123",
            causation_id="cause-456",
            metadata={"env": "prod"},
            payload={"order_id": "X1"},
        )
        assert event.timestamp == ts
        assert event.version == "2.0.0"
        assert event.correlation_id == "corr-123"
        assert event.causation_id == "cause-456"
        assert event.metadata == {"env": "prod"}
        assert event.payload == {"order_id": "X1"}

    def test_two_events_have_different_ids(self) -> None:
        e1 = Event(event_type="system.startup", source="kernel")
        e2 = Event(event_type="system.startup", source="kernel")
        assert e1.event_id != e2.event_id

    def test_event_is_frozen(self) -> None:
        from pydantic import ValidationError

        event = Event(event_type="system.startup", source="kernel")
        with pytest.raises((ValidationError, TypeError, AttributeError)):
            event.event_type = "mutated"  # type: ignore[misc]


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


class TestEventValidation:
    def test_empty_event_type_raises(self) -> None:
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            Event(event_type="", source="kernel")

    def test_whitespace_event_type_raises(self) -> None:
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            Event(event_type="   ", source="kernel")

    def test_invalid_characters_in_event_type_raises(self) -> None:
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            Event(event_type="system/startup", source="kernel")

    def test_empty_source_raises(self) -> None:
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            Event(event_type="system.startup", source="")

    def test_naive_datetime_raises(self) -> None:
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            Event(
                event_type="system.startup",
                source="kernel",
                timestamp=datetime(2024, 1, 1, 0, 0, 0),  # naive
            )

    def test_wildcard_star_is_valid(self) -> None:
        event = Event(event_type="*", source="kernel")
        assert event.event_type == "*"

    def test_wildcard_suffix_is_valid(self) -> None:
        event = Event(event_type="system.*", source="kernel")
        assert event.event_type == "system.*"


# ---------------------------------------------------------------------------
# Category
# ---------------------------------------------------------------------------


class TestEventCategory:
    @pytest.mark.parametrize(
        ("event_type", "expected"),
        [
            ("domain.order.created", "domain"),
            ("system.startup", "system"),
            ("lifecycle.init", "lifecycle"),
            ("diagnostic.heartbeat", "diagnostic"),
            ("custom.my_event", "custom"),
            ("unknown.event", "custom"),  # unknown prefix → custom
        ],
    )
    def test_category_from_prefix(self, event_type: str, expected: str) -> None:
        event = Event(event_type=event_type, source="test")
        assert event.category == expected


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class TestEventHelpers:
    def test_with_metadata_merges_without_mutating(self) -> None:
        original = Event(event_type="system.startup", source="kernel", metadata={"k": "v"})
        enriched = original.with_metadata(extra="yes")
        assert enriched.metadata == {"k": "v", "extra": "yes"}
        assert original.metadata == {"k": "v"}  # unchanged

    def test_with_metadata_overwrites_existing_key(self) -> None:
        original = Event(event_type="system.startup", source="kernel", metadata={"k": "old"})
        updated = original.with_metadata(k="new")
        assert updated.metadata["k"] == "new"

    def test_to_dict_returns_serialisable_dict(self) -> None:
        event = Event(event_type="system.startup", source="kernel")
        d = event.to_dict()
        assert isinstance(d, dict)
        assert isinstance(d["timestamp"], str)  # ISO 8601 string
        assert d["event_type"] == "system.startup"
        assert d["source"] == "kernel"

    def test_repr_contains_key_fields(self) -> None:
        event = Event(event_type="system.startup", source="kernel")
        r = repr(event)
        assert "system.startup" in r
        assert "kernel" in r
        assert event.event_id in r


# ---------------------------------------------------------------------------
# EventCategory enum
# ---------------------------------------------------------------------------


class TestEventCategoryEnum:
    def test_all_categories_accessible(self) -> None:
        assert EventCategory.DOMAIN == "domain"
        assert EventCategory.SYSTEM == "system"
        assert EventCategory.LIFECYCLE == "lifecycle"
        assert EventCategory.DIAGNOSTIC == "diagnostic"
        assert EventCategory.CUSTOM == "custom"

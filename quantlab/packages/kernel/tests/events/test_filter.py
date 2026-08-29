"""Tests for kernel.events.filter."""

from __future__ import annotations

from kernel.events.base import Event
from kernel.events.filter import (
    all_of,
    any_of,
    by_category,
    by_event_type,
    by_metadata_key,
    by_priority,
    by_source,
    negate,
)
from kernel.events.priority import EventPriority


def make_event(
    event_type: str = "system.startup",
    source: str = "kernel",
    **metadata: object,
) -> Event:
    return Event(event_type=event_type, source=source, metadata=dict(metadata))


class TestByEventType:
    def test_exact_match_passes(self) -> None:
        f = by_event_type("system.startup")
        assert f(make_event("system.startup")) is True

    def test_no_match_fails(self) -> None:
        f = by_event_type("system.startup")
        assert f(make_event("system.shutdown")) is False


class TestBySource:
    def test_exact_match_passes(self) -> None:
        f = by_source("kernel")
        assert f(make_event(source="kernel")) is True

    def test_no_match_fails(self) -> None:
        f = by_source("kernel")
        assert f(make_event(source="other")) is False


class TestByMetadataKey:
    def test_matching_key_value(self) -> None:
        f = by_metadata_key("env", "prod")
        assert f(make_event(env="prod")) is True

    def test_wrong_value_fails(self) -> None:
        f = by_metadata_key("env", "prod")
        assert f(make_event(env="staging")) is False

    def test_missing_key_fails(self) -> None:
        f = by_metadata_key("env", "prod")
        assert f(make_event()) is False


class TestByPriority:
    def test_event_with_high_priority_passes(self) -> None:
        f = by_priority(EventPriority.NORMAL)
        assert f(make_event(priority=int(EventPriority.HIGH))) is True

    def test_event_with_low_priority_fails(self) -> None:
        f = by_priority(EventPriority.NORMAL)
        assert f(make_event(priority=int(EventPriority.LOW))) is False

    def test_event_without_priority_uses_normal_default(self) -> None:
        f = by_priority(EventPriority.NORMAL)
        assert f(make_event()) is True  # defaults to NORMAL (500)

    def test_event_without_priority_fails_high_threshold(self) -> None:
        f = by_priority(EventPriority.HIGH)
        assert f(make_event()) is False  # NORMAL (500) < HIGH (750)

    def test_accepts_plain_int_threshold(self) -> None:
        f = by_priority(300)
        assert f(make_event(priority=500)) is True
        assert f(make_event(priority=200)) is False


class TestByCategory:
    def test_system_category(self) -> None:
        f = by_category("system")
        assert f(make_event("system.startup")) is True

    def test_wrong_category(self) -> None:
        f = by_category("domain")
        assert f(make_event("system.startup")) is False


class TestCompositeFilters:
    def test_all_of_passes_when_all_pass(self) -> None:
        f = all_of(by_source("kernel"), by_event_type("system.startup"))
        assert f(make_event("system.startup", source="kernel")) is True

    def test_all_of_fails_when_one_fails(self) -> None:
        f = all_of(by_source("kernel"), by_event_type("system.startup"))
        assert f(make_event("system.shutdown", source="kernel")) is False

    def test_any_of_passes_when_one_passes(self) -> None:
        f = any_of(by_source("kernel"), by_source("other"))
        assert f(make_event(source="other")) is True

    def test_any_of_fails_when_none_pass(self) -> None:
        f = any_of(by_source("kernel"), by_source("other"))
        assert f(make_event(source="third")) is False

    def test_negate_inverts_filter(self) -> None:
        f = negate(by_source("kernel"))
        assert f(make_event(source="kernel")) is False
        assert f(make_event(source="other")) is True

    def test_all_of_with_zero_filters(self) -> None:
        # Empty all_of → vacuously true
        f = all_of()
        assert f(make_event()) is True

    def test_any_of_with_zero_filters(self) -> None:
        # Empty any_of → vacuously false
        f = any_of()
        assert f(make_event()) is False

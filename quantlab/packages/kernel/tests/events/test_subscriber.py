"""Tests for kernel.events.subscriber – Subscription model."""

from __future__ import annotations

from kernel.events.base import Event
from kernel.events.filter import by_source
from kernel.events.priority import EventPriority
from kernel.events.subscriber import Subscription


def make_event(event_type: str = "system.startup", source: str = "kernel") -> Event:
    return Event(event_type=event_type, source=source)


def noop(event: Event) -> None:
    pass


class TestSubscriptionTypeMatching:
    def test_exact_match(self) -> None:
        sub = Subscription(event_type="system.startup", callback=noop)
        assert sub.matches(make_event("system.startup")) is True

    def test_exact_no_match(self) -> None:
        sub = Subscription(event_type="system.startup", callback=noop)
        assert sub.matches(make_event("system.shutdown")) is False

    def test_wildcard_star_matches_all(self) -> None:
        sub = Subscription(event_type="*", callback=noop)
        assert sub.matches(make_event("anything")) is True
        assert sub.matches(make_event("domain.order.created")) is True

    def test_suffix_wildcard_matches_prefix(self) -> None:
        sub = Subscription(event_type="system.*", callback=noop)
        assert sub.matches(make_event("system.startup")) is True
        assert sub.matches(make_event("system.shutdown")) is True
        assert sub.matches(make_event("system.subsystem.event")) is True

    def test_suffix_wildcard_exact_prefix_match(self) -> None:
        # "system.*" should NOT match "systemx" – no dot separator
        sub = Subscription(event_type="system.*", callback=noop)
        assert sub.matches(make_event("systemx")) is False

    def test_suffix_wildcard_matches_prefix_itself(self) -> None:
        # "system.*" matches "system" (the prefix itself)
        sub = Subscription(event_type="system.*", callback=noop)
        assert sub.matches(make_event("system")) is True

    def test_no_cross_namespace_wildcard(self) -> None:
        sub = Subscription(event_type="domain.*", callback=noop)
        assert sub.matches(make_event("system.startup")) is False


class TestSubscriptionFilterMatching:
    def test_filter_passes(self) -> None:
        sub = Subscription(event_type="*", callback=noop, filter=by_source("kernel"))
        assert sub.matches(make_event(source="kernel")) is True

    def test_filter_blocks(self) -> None:
        sub = Subscription(event_type="*", callback=noop, filter=by_source("kernel"))
        assert sub.matches(make_event(source="other")) is False

    def test_no_filter_always_passes_type_check(self) -> None:
        sub = Subscription(event_type="*", callback=noop, filter=None)
        assert sub.matches(make_event()) is True


class TestSubscriptionDefaults:
    def test_default_priority_is_normal(self) -> None:
        sub = Subscription(event_type="*", callback=noop)
        assert sub.priority == int(EventPriority.NORMAL)

    def test_subscription_id_is_auto_generated(self) -> None:
        import uuid

        sub = Subscription(event_type="*", callback=noop)
        uuid.UUID(sub.subscription_id)  # raises if invalid

    def test_two_subscriptions_have_different_ids(self) -> None:
        s1 = Subscription(event_type="*", callback=noop)
        s2 = Subscription(event_type="*", callback=noop)
        assert s1.subscription_id != s2.subscription_id

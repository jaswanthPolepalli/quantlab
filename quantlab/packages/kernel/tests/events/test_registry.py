"""Tests for kernel.events.registry – SubscriptionRegistry."""

from __future__ import annotations

import pytest

from kernel.events.base import Event
from kernel.events.exceptions import RegistrationException
from kernel.events.priority import EventPriority
from kernel.events.registry import SubscriptionRegistry


def make_event(event_type: str = "system.startup", source: str = "kernel") -> Event:
    return Event(event_type=event_type, source=source)


def noop(event: Event) -> None:
    pass


class TestRegistration:
    def test_register_returns_subscription(self) -> None:
        registry = SubscriptionRegistry()
        sub = registry.register("system.startup", noop)
        assert sub.event_type == "system.startup"
        assert sub.callback is noop

    def test_register_increments_count(self) -> None:
        registry = SubscriptionRegistry()
        assert len(registry) == 0
        registry.register("system.startup", noop)
        assert len(registry) == 1

    def test_duplicate_callback_same_type_raises(self) -> None:
        registry = SubscriptionRegistry()
        registry.register("system.startup", noop)
        with pytest.raises(RegistrationException):
            registry.register("system.startup", noop)

    def test_same_callback_different_type_is_allowed(self) -> None:
        registry = SubscriptionRegistry()
        registry.register("system.startup", noop)
        sub2 = registry.register("system.shutdown", noop)
        assert sub2.event_type == "system.shutdown"

    def test_empty_event_type_raises(self) -> None:
        registry = SubscriptionRegistry()
        with pytest.raises(RegistrationException):
            registry.register("", noop)

    def test_non_callable_raises(self) -> None:
        registry = SubscriptionRegistry()
        with pytest.raises(RegistrationException):
            registry.register("system.startup", "not_callable")  # type: ignore[arg-type]

    def test_custom_priority_stored(self) -> None:
        registry = SubscriptionRegistry()
        sub = registry.register("system.startup", noop, priority=int(EventPriority.HIGH))
        assert sub.priority == int(EventPriority.HIGH)


class TestUnregistration:
    def test_unregister_existing_returns_true(self) -> None:
        registry = SubscriptionRegistry()
        sub = registry.register("system.startup", noop)
        assert registry.unregister(sub.subscription_id) is True
        assert len(registry) == 0

    def test_unregister_unknown_returns_false(self) -> None:
        registry = SubscriptionRegistry()
        assert registry.unregister("non-existent-id") is False

    def test_can_re_register_after_unregister(self) -> None:
        registry = SubscriptionRegistry()
        sub = registry.register("system.startup", noop)
        registry.unregister(sub.subscription_id)
        sub2 = registry.register("system.startup", noop)
        assert sub2.subscription_id != sub.subscription_id


class TestMatching:
    def test_exact_match(self) -> None:
        registry = SubscriptionRegistry()
        registry.register("system.startup", noop)
        matches = registry.matching(make_event("system.startup"))
        assert len(matches) == 1

    def test_no_match(self) -> None:
        registry = SubscriptionRegistry()
        registry.register("system.shutdown", noop)
        matches = registry.matching(make_event("system.startup"))
        assert len(matches) == 0

    def test_wildcard_matches_all(self) -> None:
        registry = SubscriptionRegistry()
        registry.register("*", noop)
        assert len(registry.matching(make_event("anything"))) == 1

    def test_priority_ordering(self) -> None:
        registry = SubscriptionRegistry()
        results: list[int] = []

        def cb_low(e: Event) -> None:
            results.append(1)

        def cb_high(e: Event) -> None:
            results.append(2)

        registry.register("system.startup", cb_low, priority=int(EventPriority.LOW))
        registry.register("system.startup", cb_high, priority=int(EventPriority.HIGH))

        matches = registry.matching(make_event("system.startup"))
        priorities = [m.priority for m in matches]
        assert priorities == sorted(priorities, reverse=True)

    def test_multiple_matching_subscriptions(self) -> None:
        registry = SubscriptionRegistry()

        def cb1(e: Event) -> None:
            pass

        def cb2(e: Event) -> None:
            pass

        registry.register("*", cb1)
        registry.register("system.*", cb2)
        matches = registry.matching(make_event("system.startup"))
        assert len(matches) == 2


class TestClear:
    def test_clear_removes_all(self) -> None:
        registry = SubscriptionRegistry()
        registry.register("system.startup", noop)
        registry.clear()
        assert len(registry) == 0

    def test_can_register_after_clear(self) -> None:
        registry = SubscriptionRegistry()
        registry.register("system.startup", noop)
        registry.clear()
        registry.register("system.startup", noop)
        assert len(registry) == 1


class TestRegisteredEventTypes:
    def test_returns_set_of_patterns(self) -> None:
        registry = SubscriptionRegistry()

        def cb1(e: Event) -> None:
            pass

        def cb2(e: Event) -> None:
            pass

        registry.register("system.startup", cb1)
        registry.register("domain.*", cb2)
        types = registry.registered_event_types()
        assert "system.startup" in types
        assert "domain.*" in types

    def test_empty_when_no_subscriptions(self) -> None:
        registry = SubscriptionRegistry()
        assert registry.registered_event_types() == set()


class TestIterAndGet:
    def test_all_returns_all_subscriptions(self) -> None:
        registry = SubscriptionRegistry()
        registry.register("system.startup", noop)
        all_subs = registry.all()
        assert len(all_subs) == 1

    def test_iter_yields_subscriptions(self) -> None:
        registry = SubscriptionRegistry()
        registry.register("system.startup", noop)
        items = list(registry)
        assert len(items) == 1

    def test_get_by_id(self) -> None:
        registry = SubscriptionRegistry()
        sub = registry.register("system.startup", noop)
        retrieved = registry.get(sub.subscription_id)
        assert retrieved is not None
        assert retrieved.subscription_id == sub.subscription_id

    def test_get_unknown_id_returns_none(self) -> None:
        registry = SubscriptionRegistry()
        assert registry.get("unknown") is None

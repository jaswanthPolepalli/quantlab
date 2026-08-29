"""Tests for kernel.events.dispatcher – EventDispatcher (core integration)."""

from __future__ import annotations

from typing import Any

import pytest

from kernel.events.base import Event
from kernel.events.dispatcher import EventDispatcher
from kernel.events.exceptions import DispatchException, RegistrationException, SubscriberException
from kernel.events.filter import by_source
from kernel.events.middleware import (
    MetadataMiddleware,
    Middleware,
    NextHandler,
    RejectingMiddleware,
)
from kernel.events.priority import EventPriority

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_event(
    event_type: str = "system.startup",
    source: str = "kernel",
    **kwargs: Any,
) -> Event:
    return Event(event_type=event_type, source=source, **kwargs)


def make_dispatcher(**kwargs: Any) -> EventDispatcher:
    return EventDispatcher(**kwargs)


# ---------------------------------------------------------------------------
# Subscribe / Unsubscribe
# ---------------------------------------------------------------------------


class TestSubscribeUnsubscribe:
    def test_subscribe_returns_subscription(self) -> None:
        d = make_dispatcher()
        sub = d.subscribe("system.startup", lambda e: None)
        assert sub.event_type == "system.startup"

    def test_subscribe_duplicate_callback_raises(self) -> None:
        d = make_dispatcher()

        def cb(e: Event) -> None:
            pass

        d.subscribe("system.startup", cb)
        with pytest.raises(RegistrationException):
            d.subscribe("system.startup", cb)

    def test_unsubscribe_existing_returns_true(self) -> None:
        d = make_dispatcher()
        sub = d.subscribe("system.startup", lambda e: None)
        assert d.unsubscribe(sub.subscription_id) is True

    def test_unsubscribe_unknown_returns_false(self) -> None:
        d = make_dispatcher()
        assert d.unsubscribe("nonexistent") is False

    def test_clear_removes_all_subscriptions(self) -> None:
        d = make_dispatcher()
        d.subscribe("system.startup", lambda e: None)
        d.clear()
        assert d.list_subscribers() == []

    def test_list_subscribers_returns_all(self) -> None:
        d = make_dispatcher()

        def cb1(e: Event) -> None:
            pass

        def cb2(e: Event) -> None:
            pass

        d.subscribe("system.startup", cb1)
        d.subscribe("domain.*", cb2)
        subs = d.list_subscribers()
        assert len(subs) == 2


# ---------------------------------------------------------------------------
# Publish / Dispatch
# ---------------------------------------------------------------------------


class TestPublish:
    def test_publish_calls_matching_subscriber(self) -> None:
        d = make_dispatcher()
        received: list[Event] = []
        d.subscribe("system.startup", received.append)
        d.publish(make_event("system.startup"))
        assert len(received) == 1

    def test_publish_returns_event(self) -> None:
        d = make_dispatcher()
        event = make_event()
        result = d.publish(event)
        assert isinstance(result, Event)

    def test_dispatch_alias_works(self) -> None:
        d = make_dispatcher()
        received: list[Event] = []
        d.subscribe("system.startup", received.append)
        d.dispatch(make_event("system.startup"))
        assert len(received) == 1

    def test_no_subscribers_publish_succeeds(self) -> None:
        d = make_dispatcher()
        result = d.publish(make_event())
        assert result is not None

    def test_wildcard_subscriber_receives_all(self) -> None:
        d = make_dispatcher()
        received: list[Event] = []
        d.subscribe("*", received.append)
        d.publish(make_event("system.startup"))
        d.publish(make_event("domain.order.created"))
        assert len(received) == 2

    def test_suffix_wildcard_subscriber(self) -> None:
        d = make_dispatcher()
        received: list[Event] = []
        d.subscribe("system.*", received.append)
        d.publish(make_event("system.startup"))
        d.publish(make_event("system.shutdown"))
        d.publish(make_event("domain.order.created"))
        assert len(received) == 2


# ---------------------------------------------------------------------------
# Priority ordering
# ---------------------------------------------------------------------------


class TestPriorityOrdering:
    def test_higher_priority_called_first(self) -> None:
        d = make_dispatcher()
        call_order: list[str] = []

        def low(e: Event) -> None:
            call_order.append("low")

        def high(e: Event) -> None:
            call_order.append("high")

        d.subscribe("system.startup", low, priority=EventPriority.LOW)
        d.subscribe("system.startup", high, priority=EventPriority.HIGH)
        d.publish(make_event("system.startup"))
        assert call_order == ["high", "low"]

    def test_critical_before_normal_before_monitor(self) -> None:
        d = make_dispatcher()
        order: list[str] = []

        def critical(e: Event) -> None:
            order.append("critical")

        def normal(e: Event) -> None:
            order.append("normal")

        def monitor(e: Event) -> None:
            order.append("monitor")

        d.subscribe("*", monitor, priority=EventPriority.MONITOR)
        d.subscribe("*", critical, priority=EventPriority.CRITICAL)
        d.subscribe("*", normal, priority=EventPriority.NORMAL)
        d.publish(make_event())
        assert order == ["critical", "normal", "monitor"]


# ---------------------------------------------------------------------------
# Filtering
# ---------------------------------------------------------------------------


class TestFiltering:
    def test_filter_blocks_event_from_subscriber(self) -> None:
        d = make_dispatcher()
        received: list[Event] = []
        d.subscribe("*", received.append, filter=by_source("kernel"))
        d.publish(make_event(source="other"))
        assert len(received) == 0

    def test_filter_passes_matching_event(self) -> None:
        d = make_dispatcher()
        received: list[Event] = []
        d.subscribe("*", received.append, filter=by_source("kernel"))
        d.publish(make_event(source="kernel"))
        assert len(received) == 1


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------


class TestErrorHandling:
    def test_subscriber_error_continues_to_next(self) -> None:
        d = make_dispatcher(raise_on_subscriber_error=False)
        results: list[str] = []

        def bad(e: Event) -> None:
            raise RuntimeError("boom")

        def good(e: Event) -> None:
            results.append("ok")

        d.subscribe("system.startup", bad, priority=EventPriority.HIGH)
        d.subscribe("system.startup", good, priority=EventPriority.LOW)
        d.publish(make_event("system.startup"))
        assert results == ["ok"]

    def test_raise_on_subscriber_error_propagates(self) -> None:
        d = make_dispatcher(raise_on_subscriber_error=True)

        def bad(e: Event) -> None:
            raise RuntimeError("boom")

        d.subscribe("system.startup", bad)
        with pytest.raises(SubscriberException):
            d.publish(make_event("system.startup"))

    def test_subscriber_error_increments_failure_counter(self) -> None:
        d = make_dispatcher(raise_on_subscriber_error=False)

        def bad(e: Event) -> None:
            raise RuntimeError("boom")

        d.subscribe("system.startup", bad)
        d.publish(make_event("system.startup"))
        diag = d.diagnostics()
        assert diag.dispatch_failures == 1

    def test_middleware_exception_raises_dispatch_exception(self) -> None:
        d = make_dispatcher()

        class ExplodingMW(Middleware):
            def process(self, event: Event, next_handler: NextHandler) -> Event | None:
                raise ValueError("middleware exploded")

        d.add_middleware(ExplodingMW())
        with pytest.raises(DispatchException):
            d.publish(make_event())


# ---------------------------------------------------------------------------
# Middleware integration
# ---------------------------------------------------------------------------


class TestMiddlewareIntegration:
    def test_add_middleware_enriches_event(self) -> None:
        d = make_dispatcher()
        d.add_middleware(MetadataMiddleware(env="test"))
        received: list[Event] = []
        d.subscribe("*", received.append)
        d.publish(make_event())
        assert received[0].metadata.get("env") == "test"

    def test_remove_middleware_returns_true(self) -> None:
        d = make_dispatcher()
        mw = MetadataMiddleware(x="y")
        d.add_middleware(mw)
        assert d.remove_middleware(mw) is True

    def test_remove_nonexistent_middleware_returns_false(self) -> None:
        d = make_dispatcher()
        mw = MetadataMiddleware(x="y")
        assert d.remove_middleware(mw) is False

    def test_rejecting_middleware_skips_subscribers(self) -> None:
        d = make_dispatcher()
        d.add_middleware(RejectingMiddleware(lambda e: True))
        received: list[Event] = []
        d.subscribe("*", received.append)
        d.publish(make_event())
        assert len(received) == 0


# ---------------------------------------------------------------------------
# History integration
# ---------------------------------------------------------------------------


class TestHistoryIntegration:
    def test_published_events_are_in_history(self) -> None:
        d = make_dispatcher()
        d.publish(make_event("system.startup"))
        d.publish(make_event("system.shutdown"))
        assert len(d.history) == 2

    def test_history_last_is_most_recent(self) -> None:
        d = make_dispatcher()
        d.publish(make_event("system.startup"))
        e2 = d.publish(make_event("system.shutdown"))
        assert d.history.last() is e2

    def test_history_respects_max_size(self) -> None:
        d = EventDispatcher(history_size=2)
        d.publish(make_event("system.startup"))
        d.publish(make_event("system.shutdown"))
        d.publish(make_event("system.restart"))
        assert len(d.history) == 2


# ---------------------------------------------------------------------------
# Diagnostics integration
# ---------------------------------------------------------------------------


class TestDiagnosticsIntegration:
    def test_subscriber_count_reflects_subscriptions(self) -> None:
        d = make_dispatcher()
        d.subscribe("system.startup", lambda e: None)
        diag = d.diagnostics()
        assert diag.subscriber_count == 1

    def test_published_count_increments(self) -> None:
        d = make_dispatcher()
        d.publish(make_event())
        d.publish(make_event())
        diag = d.diagnostics()
        assert diag.published_count == 2

    def test_average_dispatch_time_is_positive(self) -> None:
        d = make_dispatcher()
        d.publish(make_event())
        diag = d.diagnostics()
        assert diag.average_dispatch_time_ns >= 0.0

    def test_registered_event_types_in_diagnostics(self) -> None:
        d = make_dispatcher()
        d.subscribe("system.*", lambda e: None)
        diag = d.diagnostics()
        assert "system.*" in diag.registered_event_types


# ---------------------------------------------------------------------------
# Deduplication
# ---------------------------------------------------------------------------


class TestDeduplication:
    def test_same_callback_not_called_twice(self) -> None:
        d = make_dispatcher()
        call_count: list[int] = [0]

        def cb(e: Event) -> None:
            call_count[0] += 1

        d.subscribe("system.startup", cb)
        # Attempt to register the same callback again (should raise, not silently add)
        with pytest.raises(RegistrationException):
            d.subscribe("system.startup", cb)

        d.publish(make_event("system.startup"))
        assert call_count[0] == 1  # only called once


# ---------------------------------------------------------------------------
# Repr
# ---------------------------------------------------------------------------


class TestRepr:
    def test_repr_contains_useful_info(self) -> None:
        d = make_dispatcher()
        r = repr(d)
        assert "EventDispatcher" in r

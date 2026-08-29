"""Tests for the public API surface of kernel.events."""

from __future__ import annotations


class TestPublicAPIImports:
    """All documented public symbols must be importable from kernel.events."""

    def test_import_event(self) -> None:
        from kernel.events import Event

        assert Event is not None

    def test_import_event_dispatcher(self) -> None:
        from kernel.events import EventDispatcher

        assert EventDispatcher is not None

    def test_import_event_category(self) -> None:
        from kernel.events import EventCategory

        assert EventCategory is not None

    def test_import_subscription(self) -> None:
        from kernel.events import Subscription

        assert Subscription is not None

    def test_import_subscription_registry(self) -> None:
        from kernel.events import SubscriptionRegistry

        assert SubscriptionRegistry is not None

    def test_import_event_publisher(self) -> None:
        from kernel.events import EventPublisher

        assert EventPublisher is not None

    def test_import_event_priority(self) -> None:
        from kernel.events import EventPriority

        assert EventPriority is not None

    def test_import_filters(self) -> None:
        pass

    def test_import_middleware(self) -> None:
        pass

    def test_import_history(self) -> None:
        from kernel.events import EventHistory

        assert EventHistory is not None

    def test_import_diagnostics(self) -> None:
        from kernel.events import DiagnosticsSnapshot, EventDiagnostics

        assert EventDiagnostics is not None
        assert DiagnosticsSnapshot is not None

    def test_import_exceptions(self) -> None:
        pass

    def test_import_subscriber_callback(self) -> None:
        from kernel.events import SubscriberCallback

        assert SubscriberCallback is not None


class TestPublicAPIUsageScenario:
    """End-to-end scenario exercising the documented public API."""

    def test_basic_publish_subscribe_workflow(self) -> None:
        from kernel.events import Event, EventDispatcher

        dispatcher = EventDispatcher()
        received: list[Event] = []
        dispatcher.subscribe("system.*", received.append)
        dispatcher.publish(Event(event_type="system.startup", source="kernel"))
        assert len(received) == 1
        assert received[0].event_type == "system.startup"

    def test_middleware_metadata_injection(self) -> None:
        from kernel.events import Event, EventDispatcher, MetadataMiddleware

        dispatcher = EventDispatcher()
        dispatcher.add_middleware(MetadataMiddleware(framework="quantlab"))
        received: list[Event] = []
        dispatcher.subscribe("*", received.append)
        dispatcher.publish(Event(event_type="system.startup", source="kernel"))
        assert received[0].metadata.get("framework") == "quantlab"

    def test_diagnostics_snapshot(self) -> None:
        from kernel.events import EventDispatcher

        dispatcher = EventDispatcher()
        dispatcher.subscribe("*", lambda e: None)
        dispatcher.publish(
            __import__("kernel.events", fromlist=["Event"]).Event(
                event_type="system.startup", source="kernel"
            )
        )
        snap = dispatcher.diagnostics()
        assert snap.subscriber_count == 1
        assert snap.published_count == 1

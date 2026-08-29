"""Tests for kernel.events.publisher – EventPublisher."""

from __future__ import annotations

from kernel.events.base import Event
from kernel.events.dispatcher import EventDispatcher
from kernel.events.publisher import EventPublisher


class TestEventPublisher:
    def setup_method(self) -> None:
        self.dispatcher = EventDispatcher()
        self.received: list[Event] = []
        self.dispatcher.subscribe("*", self.received.append)

    def test_publish_emits_event(self) -> None:
        publisher = EventPublisher(self.dispatcher)
        publisher.publish("system.startup")
        assert len(self.received) == 1

    def test_default_source_is_class_name(self) -> None:
        publisher = EventPublisher(self.dispatcher)
        publisher.publish("system.startup")
        assert self.received[0].source == "EventPublisher"

    def test_custom_source(self) -> None:
        publisher = EventPublisher(self.dispatcher, source="my-service")
        publisher.publish("system.startup")
        assert self.received[0].source == "my-service"

    def test_payload_is_passed(self) -> None:
        publisher = EventPublisher(self.dispatcher)
        publisher.publish("system.startup", payload={"key": "value"})
        assert self.received[0].payload == {"key": "value"}

    def test_metadata_is_passed(self) -> None:
        publisher = EventPublisher(self.dispatcher)
        publisher.publish("system.startup", metadata={"env": "test"})
        assert self.received[0].metadata.get("env") == "test"

    def test_correlation_id_passed(self) -> None:
        publisher = EventPublisher(self.dispatcher)
        publisher.publish("system.startup", correlation_id="corr-123")
        assert self.received[0].correlation_id == "corr-123"

    def test_causation_id_passed(self) -> None:
        publisher = EventPublisher(self.dispatcher)
        publisher.publish("system.startup", causation_id="cause-456")
        assert self.received[0].causation_id == "cause-456"

    def test_version_passed(self) -> None:
        publisher = EventPublisher(self.dispatcher)
        publisher.publish("system.startup", version="2.0.0")
        assert self.received[0].version == "2.0.0"

    def test_returns_event_instance(self) -> None:
        publisher = EventPublisher(self.dispatcher)
        result = publisher.publish("system.startup")
        assert isinstance(result, Event)

    def test_dispatcher_property(self) -> None:
        publisher = EventPublisher(self.dispatcher)
        assert publisher.dispatcher is self.dispatcher

    def test_source_property(self) -> None:
        publisher = EventPublisher(self.dispatcher, source="svc")
        assert publisher.source == "svc"

    def test_subclass_uses_class_name_as_default_source(self) -> None:
        class MyComponent(EventPublisher):
            pass

        publisher = MyComponent(self.dispatcher)
        publisher.publish("system.startup")
        assert self.received[0].source == "MyComponent"

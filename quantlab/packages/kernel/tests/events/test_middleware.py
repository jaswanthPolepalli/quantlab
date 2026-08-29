"""Tests for kernel.events.middleware."""

from __future__ import annotations

import pytest  # noqa: TC002

from kernel.events.base import Event
from kernel.events.middleware import (
    LoggingMiddleware,
    MetadataMiddleware,
    Middleware,
    NextHandler,
    RejectingMiddleware,
    TimingMiddleware,
    build_pipeline,
)


def make_event(event_type: str = "system.startup", source: str = "kernel") -> Event:
    return Event(event_type=event_type, source=source)


# Minimal terminal that passes through unchanged
def passthrough(event: Event) -> Event | None:
    return event


# Terminal that always rejects
def rejecting_terminal(event: Event) -> Event | None:
    return None


class TestBuildPipeline:
    def test_empty_middleware_calls_terminal(self) -> None:
        pipeline = build_pipeline([], passthrough)
        event = make_event()
        result = pipeline(event)
        assert result is event

    def test_single_middleware_in_chain(self) -> None:
        log: list[str] = []

        class TrackingMW(Middleware):
            def process(self, event: Event, next_handler: NextHandler) -> Event | None:
                log.append("before")
                result = next_handler(event)
                log.append("after")
                return result

        pipeline = build_pipeline([TrackingMW()], passthrough)
        pipeline(make_event())
        assert log == ["before", "after"]

    def test_middleware_order_is_left_to_right(self) -> None:
        log: list[int] = []

        class MWA(Middleware):
            def process(self, event: Event, next_handler: NextHandler) -> Event | None:
                log.append(1)
                return next_handler(event)

        class MWB(Middleware):
            def process(self, event: Event, next_handler: NextHandler) -> Event | None:
                log.append(2)
                return next_handler(event)

        pipeline = build_pipeline([MWA(), MWB()], passthrough)
        pipeline(make_event())
        assert log == [1, 2]

    def test_pipeline_stops_when_middleware_returns_none(self) -> None:
        reached_terminal = []

        def terminal(event: Event) -> Event | None:
            reached_terminal.append(True)
            return event

        class BlockingMW(Middleware):
            def process(self, event: Event, next_handler: NextHandler) -> Event | None:
                return None  # reject

        pipeline = build_pipeline([BlockingMW()], terminal)
        result = pipeline(make_event())
        assert result is None
        assert reached_terminal == []


class TestTimingMiddleware:
    def test_injects_dispatch_duration_into_metadata(self) -> None:
        mw = TimingMiddleware()
        pipeline = build_pipeline([mw], passthrough)
        result = pipeline(make_event())
        assert result is not None
        assert "_dispatch_duration_ns" in result.metadata
        assert isinstance(result.metadata["_dispatch_duration_ns"], int)

    def test_result_none_when_terminal_rejects(self) -> None:
        mw = TimingMiddleware()
        pipeline = build_pipeline([mw], rejecting_terminal)
        result = pipeline(make_event())
        assert result is None


class TestMetadataMiddleware:
    def test_merges_static_metadata(self) -> None:
        mw = MetadataMiddleware(env="prod", region="us-east")
        pipeline = build_pipeline([mw], passthrough)
        result = pipeline(make_event())
        assert result is not None
        assert result.metadata["env"] == "prod"
        assert result.metadata["region"] == "us-east"

    def test_does_not_remove_existing_metadata(self) -> None:
        event = Event(event_type="system.startup", source="kernel", metadata={"existing": "yes"})
        mw = MetadataMiddleware(extra="added")
        pipeline = build_pipeline([mw], passthrough)
        result = pipeline(event)
        assert result is not None
        assert result.metadata["existing"] == "yes"
        assert result.metadata["extra"] == "added"

    def test_payload_not_modified(self) -> None:
        event = Event(event_type="system.startup", source="kernel", payload={"x": 1})
        mw = MetadataMiddleware(env="test")
        pipeline = build_pipeline([mw], passthrough)
        result = pipeline(event)
        assert result is not None
        assert result.payload == {"x": 1}


class TestRejectingMiddleware:
    def test_rejects_matching_event(self) -> None:
        mw = RejectingMiddleware(lambda e: e.source == "blocked")
        pipeline = build_pipeline([mw], passthrough)
        event = Event(event_type="system.startup", source="blocked")
        result = pipeline(event)
        assert result is None

    def test_passes_non_matching_event(self) -> None:
        mw = RejectingMiddleware(lambda e: e.source == "blocked")
        pipeline = build_pipeline([mw], passthrough)
        event = Event(event_type="system.startup", source="allowed")
        result = pipeline(event)
        assert result is not None


class TestLoggingMiddleware:
    def test_logs_before_and_after(self) -> None:
        messages: list[str] = []
        mw = LoggingMiddleware(log_fn=messages.append)
        pipeline = build_pipeline([mw], passthrough)
        pipeline(make_event())
        assert len(messages) == 2
        assert any("before" in m for m in messages)
        assert any("after" in m for m in messages)

    def test_logs_rejected_status(self) -> None:
        messages: list[str] = []
        mw = LoggingMiddleware(log_fn=messages.append)
        pipeline = build_pipeline([mw], rejecting_terminal)
        pipeline(make_event())
        assert any("rejected" in m for m in messages)

    def test_log_before_only(self) -> None:
        messages: list[str] = []
        mw = LoggingMiddleware(log_fn=messages.append, log_before=True, log_after=False)
        pipeline = build_pipeline([mw], passthrough)
        pipeline(make_event())
        assert len(messages) == 1
        assert "before" in messages[0]

    def test_log_after_only(self) -> None:
        messages: list[str] = []
        mw = LoggingMiddleware(log_fn=messages.append, log_before=False, log_after=True)
        pipeline = build_pipeline([mw], passthrough)
        pipeline(make_event())
        assert len(messages) == 1
        assert "after" in messages[0]

    def test_default_log_fn_writes_to_stderr(self, capsys: pytest.CaptureFixture[str]) -> None:
        mw = LoggingMiddleware()
        pipeline = build_pipeline([mw], passthrough)
        pipeline(make_event())
        captured = capsys.readouterr()
        # default fn prints to stderr
        assert "system.startup" in captured.err

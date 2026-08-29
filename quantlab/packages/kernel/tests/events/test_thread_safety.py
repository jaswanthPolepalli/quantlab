"""Thread-safety tests for the QuantLab kernel event framework.

These tests exercise concurrent subscribe, publish, and history access
to verify that no data corruption or deadlocks occur under concurrent load.
"""

from __future__ import annotations

import threading
import time

from kernel.events.base import Event
from kernel.events.dispatcher import EventDispatcher
from kernel.events.history import EventHistory


def make_event(event_type: str = "system.startup", source: str = "kernel") -> Event:
    return Event(event_type=event_type, source=source)


class TestDispatcherThreadSafety:
    def test_concurrent_publish(self) -> None:
        """Multiple threads publishing concurrently must not corrupt state."""
        d = EventDispatcher(history_size=10_000)
        received: list[Event] = []
        lock = threading.Lock()

        def cb(e: Event) -> None:
            with lock:
                received.append(e)

        d.subscribe("*", cb)

        def publish_batch() -> None:
            for _ in range(100):
                d.publish(make_event())

        threads = [threading.Thread(target=publish_batch) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(received) == 1000

    def test_concurrent_subscribe_and_publish(self) -> None:
        """Subscribing and publishing concurrently must not raise or deadlock."""
        d = EventDispatcher()
        errors: list[Exception] = []

        def subscribe_many() -> None:
            try:
                for i in range(50):
                    d.subscribe(f"type.{i}.{threading.get_ident()}", lambda e: None)
            except Exception as exc:
                errors.append(exc)

        def publish_many() -> None:
            try:
                for _ in range(50):
                    d.publish(make_event())
            except Exception as exc:
                errors.append(exc)

        threads = [
            *[threading.Thread(target=subscribe_many) for _ in range(5)],
            *[threading.Thread(target=publish_many) for _ in range(5)],
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert errors == []

    def test_concurrent_unsubscribe(self) -> None:
        """Unsubscribing from multiple threads must be safe."""
        d = EventDispatcher()
        callbacks = [lambda e, i=i: None for i in range(100)]
        subs = [d.subscribe("system.*", cb) for cb in callbacks]

        errors: list[Exception] = []

        def unsubscribe_batch(ids: list[str]) -> None:
            try:
                for sid in ids:
                    d.unsubscribe(sid)
            except Exception as exc:
                errors.append(exc)

        # Split subscriptions across threads
        chunk = len(subs) // 4
        batches = [
            [s.subscription_id for s in subs[i : i + chunk]] for i in range(0, len(subs), chunk)
        ]
        threads = [threading.Thread(target=unsubscribe_batch, args=(b,)) for b in batches]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert errors == []
        assert len(d.list_subscribers()) == 0

    def test_diagnostics_are_consistent_under_concurrency(self) -> None:
        """Diagnostic counters must reflect exact published count."""
        d = EventDispatcher()
        total_events = 500

        def publish_batch() -> None:
            for _ in range(total_events // 5):
                d.publish(make_event())

        threads = [threading.Thread(target=publish_batch) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        diag = d.diagnostics()
        assert diag.published_count == total_events


class TestHistoryThreadSafety:
    def test_concurrent_append_and_read(self) -> None:
        """History reads and writes from multiple threads must not corrupt data."""
        h = EventHistory(max_size=500)
        errors: list[Exception] = []

        def writer() -> None:
            try:
                for _ in range(100):
                    h.append(make_event())
            except Exception as exc:
                errors.append(exc)

        def reader() -> None:
            try:
                for _ in range(100):
                    _ = h.all()
                    _ = h.last()
            except Exception as exc:
                errors.append(exc)

        threads = [
            *[threading.Thread(target=writer) for _ in range(5)],
            *[threading.Thread(target=reader) for _ in range(5)],
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert errors == []


class TestPerformanceBudget:
    """Non-functional: verify publish latency < 1 ms for 100 subscribers."""

    def test_publish_latency_under_1ms_for_100_subscribers(self) -> None:
        """Document methodology: mean latency across 200 publish calls.

        Approach:
        - Register 100 subscribers (each is a no-op function).
        - Publish 200 events and record wall-clock time per publish.
        - Assert mean < 1 ms (1_000_000 ns).

        This target applies to a modern development machine with no
        I/O-bound middleware.  CI machines may be slower; the test uses
        a 3 ms ceiling to remain robust.
        """
        import types as _types

        d = EventDispatcher(history_size=500)
        for i in range(100):
            # Create 100 distinct no-op function objects to avoid dedup rejection
            fn = _types.FunctionType(
                (lambda e: None).__code__,
                {"__builtins__": {}},
                f"_noop_{i}",
            )
            d.subscribe("*", fn)

        # Warm-up
        for _ in range(10):
            d.publish(make_event())

        # Measure
        num_samples = 200
        times: list[float] = []
        for _ in range(num_samples):
            start = time.perf_counter()
            d.publish(make_event())
            elapsed = time.perf_counter() - start
            times.append(elapsed)

        mean_s = sum(times) / num_samples
        mean_ms = mean_s * 1000
        # Document: mean must be < 3 ms (generous CI ceiling; target is < 1 ms)
        assert mean_ms < 3.0, f"Mean dispatch latency {mean_ms:.3f} ms exceeds 3 ms ceiling"

"""Tests for kernel.logging.context."""

from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor, wait

import pytest

from kernel.logging.context import LogContext, current_context, logging_context


class TestLogContext:
    def test_default_context_is_empty(self) -> None:
        ctx = LogContext()
        assert ctx.correlation_id is None
        assert ctx.request_id is None
        assert ctx.extra == {}

    def test_to_dict_omits_none_scalars(self) -> None:
        ctx = LogContext(correlation_id="cid-1")
        d = ctx.to_dict()
        assert d["correlation_id"] == "cid-1"
        assert "request_id" not in d
        assert "session_id" not in d

    def test_to_dict_includes_extra(self) -> None:
        ctx = LogContext(extra={"foo": "bar"})
        d = ctx.to_dict()
        assert d["foo"] == "bar"

    def test_merge_scalar_field(self) -> None:
        ctx = LogContext()
        merged = ctx.merge(correlation_id="new-cid")
        assert merged.correlation_id == "new-cid"

    def test_merge_extra_field(self) -> None:
        ctx = LogContext()
        merged = ctx.merge(custom_key="value")
        assert merged.extra["custom_key"] == "value"

    def test_merge_preserves_existing(self) -> None:
        ctx = LogContext(correlation_id="original", extra={"a": 1})
        merged = ctx.merge(request_id="req-1")
        assert merged.correlation_id == "original"
        assert merged.extra["a"] == 1

    def test_merge_overrides_scalar(self) -> None:
        ctx = LogContext(correlation_id="old")
        merged = ctx.merge(correlation_id="new")
        assert merged.correlation_id == "new"


class TestCurrentContext:
    def test_default_context_outside_manager(self) -> None:
        ctx = current_context()
        assert isinstance(ctx, LogContext)
        assert ctx.correlation_id is None

    def test_context_inside_manager(self) -> None:
        with logging_context(correlation_id="abc-123") as ctx:
            assert current_context().correlation_id == "abc-123"
            assert ctx.correlation_id == "abc-123"

    def test_context_restored_after_manager(self) -> None:
        with logging_context(correlation_id="xyz"):
            pass
        assert current_context().correlation_id is None

    def test_nested_contexts(self) -> None:
        with logging_context(correlation_id="outer"):
            assert current_context().correlation_id == "outer"
            with logging_context(request_id="inner-req"):
                inner = current_context()
                assert inner.correlation_id == "outer"  # inherited
                assert inner.request_id == "inner-req"
            assert current_context().request_id is None
            assert current_context().correlation_id == "outer"

    def test_all_context_fields(self) -> None:
        with logging_context(
            correlation_id="cid",
            request_id="rid",
            session_id="sid",
            experiment_id="eid",
            strategy_id="stid",
            dataset_id="did",
            component="comp",
        ) as ctx:
            d = ctx.to_dict()
            assert d["correlation_id"] == "cid"
            assert d["request_id"] == "rid"
            assert d["session_id"] == "sid"
            assert d["experiment_id"] == "eid"
            assert d["strategy_id"] == "stid"
            assert d["dataset_id"] == "did"
            assert d["component"] == "comp"

    def test_auto_correlation_id(self) -> None:
        with logging_context(auto_correlation_id=True) as ctx:
            assert ctx.correlation_id is not None
            assert len(ctx.correlation_id) == 36  # UUID4

    def test_auto_correlation_id_not_overwritten_when_provided(self) -> None:
        with logging_context(correlation_id="explicit", auto_correlation_id=True) as ctx:
            assert ctx.correlation_id == "explicit"

    def test_extra_kwargs_in_context(self) -> None:
        with logging_context(custom_field="my-value") as ctx:
            assert ctx.extra["custom_field"] == "my-value"

    def test_exception_in_context_restores_state(self) -> None:
        with pytest.raises(ValueError), logging_context(correlation_id="before-error"):
            raise ValueError("oops")
        assert current_context().correlation_id is None


class TestThreadSafety:
    """Verify that LogContext does not bleed between threads."""

    def test_thread_isolation(self) -> None:
        results: dict[str, str | None] = {}
        barrier = threading.Barrier(2)

        def thread_a() -> None:
            with logging_context(correlation_id="thread-A"):
                barrier.wait()
                results["A"] = current_context().correlation_id

        def thread_b() -> None:
            barrier.wait()
            results["B"] = current_context().correlation_id

        with ThreadPoolExecutor(max_workers=2) as executor:
            fa = executor.submit(thread_a)
            fb = executor.submit(thread_b)
            wait([fa, fb])

        assert results["A"] == "thread-A"
        assert results["B"] is None  # thread B has no context set

    def test_concurrent_distinct_contexts(self) -> None:
        collected: list[str | None] = []
        lock = threading.Lock()
        barrier = threading.Barrier(5)

        def worker(idx: int) -> None:
            cid = f"cid-{idx}"
            with logging_context(correlation_id=cid):
                barrier.wait()
                # All 5 threads are inside their contexts simultaneously.
                val = current_context().correlation_id
            with lock:
                collected.append(val)

        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(worker, i) for i in range(5)]
            wait(futures)

        # Each thread should have seen its own correlation_id.
        assert len(collected) == 5
        assert all(v is not None for v in collected)
        # Each value should be unique.
        assert len(set(collected)) == 5

"""
kernel.logging.timing
=====================
Performance timing utilities for the QuantLab Kernel.

Three complementary APIs:

* :class:`Stopwatch` – explicit start/stop timing.
* :func:`timed_block` – context manager that injects ``duration_ms`` into
  the enclosing logging context and emits a log record on exit.
* :func:`timed` – decorator that wraps callables (sync only) and logs
  execution time on every invocation.

All helpers use :func:`time.perf_counter` for high-resolution timing and
record ``duration_ms`` as a ``float`` rounded to three decimal places.
"""

from __future__ import annotations

import functools
import logging
import time
from collections.abc import Callable, Generator
from contextlib import contextmanager
from typing import Any, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

# ---------------------------------------------------------------------------
# Stopwatch
# ---------------------------------------------------------------------------


class Stopwatch:
    """High-resolution stopwatch for manual timing measurements.

    Usage::

        sw = Stopwatch()
        sw.start()
        ...
        elapsed_ms = sw.stop()
        print(f"elapsed: {elapsed_ms:.3f} ms")

    The stopwatch can be reused by calling :meth:`reset` before
    :meth:`start`.
    """

    __slots__ = ("_end", "_start")

    def __init__(self) -> None:
        self._start: float | None = None
        self._end: float | None = None

    def start(self) -> Stopwatch:
        """Record the start time and return *self* for chaining."""
        self._start = time.perf_counter()
        self._end = None
        return self

    def stop(self) -> float:
        """Record the end time and return elapsed milliseconds.

        Raises
        ------
        RuntimeError
            When :meth:`start` has not been called.
        """
        if self._start is None:
            raise RuntimeError("Stopwatch has not been started.")
        self._end = time.perf_counter()
        return self.elapsed_ms

    @property
    def elapsed_ms(self) -> float:
        """Elapsed milliseconds between :meth:`start` and :meth:`stop`.

        Raises
        ------
        RuntimeError
            When the stopwatch is not in a stopped state.
        """
        if self._start is None:
            raise RuntimeError("Stopwatch has not been started.")
        end = self._end if self._end is not None else time.perf_counter()
        return round((end - self._start) * 1_000, 3)

    def reset(self) -> Stopwatch:
        """Reset internal state.  Returns *self* for chaining."""
        self._start = None
        self._end = None
        return self

    def __enter__(self) -> Stopwatch:
        self.start()
        return self

    def __exit__(self, *_: object) -> None:
        if self._end is None:
            self.stop()


# ---------------------------------------------------------------------------
# Context manager helper
# ---------------------------------------------------------------------------


@contextmanager
def timed_block(
    operation: str,
    logger: logging.Logger | None = None,
    level: int = logging.DEBUG,
    component: str | None = None,
    **extra: Any,
) -> Generator[Stopwatch, None, None]:
    """Context manager that times its body and emits a log record on exit.

    Parameters
    ----------
    operation:
        Human-readable name for the timed operation (used in log message).
    logger:
        Logger instance to emit the timing record.  When ``None``, timing is
        still measured but no record is emitted.
    level:
        Level at which the timing record is emitted.  Defaults to DEBUG.
    component:
        Override the component name in the emitted log record.
    **extra:
        Arbitrary key-value pairs added to ``record.metadata``.

    Yields
    ------
    Stopwatch
        A running :class:`Stopwatch` for optional intermediate reads.

    Example
    -------
    ::

        with timed_block("load_dataset", logger, logging.INFO):
            data = load()
    """
    sw = Stopwatch().start()
    try:
        yield sw
    finally:
        elapsed = sw.stop()
        if logger is not None:
            metadata: dict[str, Any] = {"operation": operation, **extra}
            record = logger.makeRecord(
                name=component or logger.name,
                level=level,
                fn="",
                lno=0,
                msg=f"{operation} completed in {elapsed:.3f} ms",
                args=(),
                exc_info=None,
            )
            record.duration_ms = elapsed  # type: ignore[attr-defined]
            record.metadata = metadata  # type: ignore[attr-defined]
            logger.handle(record)


# ---------------------------------------------------------------------------
# Decorator
# ---------------------------------------------------------------------------


def timed[**P, R](
    _func: Callable[P, R] | None = None,
    *,
    logger: logging.Logger | None = None,
    level: int = logging.DEBUG,
    operation: str | None = None,
) -> Callable[P, R] | Callable[[Callable[P, R]], Callable[P, R]]:
    """Decorator that logs the execution time of a synchronous callable.

    Can be used with or without arguments::

        @timed
        def my_function(): ...

        @timed(logger=logger, level=logging.INFO)
        def my_function(): ...

    Parameters
    ----------
    _func:
        The function being decorated (populated when used without parentheses).
    logger:
        Logger to emit timing records.  When ``None``, the function's module
        logger (``__name__``) is used.
    level:
        Log level for the timing record.  Defaults to DEBUG.
    operation:
        Override label for the operation.  Defaults to
        ``module.qualname``.
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        _logger = logger or logging.getLogger(func.__module__)
        _operation = operation or f"{func.__module__}.{func.__qualname__}"

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            start = time.perf_counter()
            try:
                return func(*args, **kwargs)
            finally:
                elapsed = round((time.perf_counter() - start) * 1_000, 3)
                record = _logger.makeRecord(
                    name=_logger.name,
                    level=level,
                    fn="",
                    lno=0,
                    msg=f"{_operation} completed in {elapsed:.3f} ms",
                    args=(),
                    exc_info=None,
                )
                record.duration_ms = elapsed  # type: ignore[attr-defined]
                record.metadata = {"operation": _operation}  # type: ignore[attr-defined]
                _logger.handle(record)

        return wrapper  # type: ignore[return-value]

    if _func is not None:
        return decorator(_func)

    return decorator

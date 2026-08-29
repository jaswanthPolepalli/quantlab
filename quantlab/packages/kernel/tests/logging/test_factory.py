"""Tests for kernel.logging.factory."""

from __future__ import annotations

import logging

from kernel.logging.factory import configure, get_logger
from kernel.logging.handlers import null_handler
from kernel.logging.levels import DEBUG, INFO, TRACE
from kernel.logging.logger import KernelLogger


class TestGetLogger:
    def test_returns_kernel_logger_instance(self) -> None:
        logger = get_logger("kernel.test.factory")
        assert isinstance(logger, KernelLogger)

    def test_same_name_returns_same_instance(self) -> None:
        a = get_logger("kernel.singleton.check")
        b = get_logger("kernel.singleton.check")
        assert a is b

    def test_different_names_return_different_instances(self) -> None:
        a = get_logger("kernel.unique.alpha")
        b = get_logger("kernel.unique.beta")
        assert a is not b

    def test_logger_name_is_preserved(self) -> None:
        logger = get_logger("kernel.name.test")
        assert logger.name == "kernel.name.test"

    def test_hierarchy_propagation(self) -> None:
        child = get_logger("kernel.parent.child")
        assert child.parent is not None

    def test_trace_method_exists(self) -> None:
        logger = get_logger("kernel.trace.method")
        assert callable(logger.trace)

    def test_audit_method_exists(self) -> None:
        logger = get_logger("kernel.audit.method")
        assert callable(logger.audit)

    def test_exception_structured_method_exists(self) -> None:
        logger = get_logger("kernel.exc.method")
        assert callable(logger.exception_structured)


class TestConfigure:
    def test_configure_sets_level(self) -> None:
        root = configure(level=DEBUG, handlers=[null_handler()])
        assert root.level == DEBUG

    def test_configure_with_string_level(self) -> None:
        root = configure(level="WARNING", handlers=[null_handler()])
        assert root.level == logging.WARNING

    def test_configure_with_trace_level(self) -> None:
        root = configure(level="TRACE", handlers=[null_handler()])
        assert root.level == TRACE

    def test_configure_replaces_handlers(self) -> None:
        h1 = null_handler()
        configure(level=INFO, handlers=[h1])
        get_logger("kernel")
        # h1 should be attached to parent root logger.
        root_logger = logging.getLogger("kernel")
        assert h1 in root_logger.handlers

    def test_configure_returns_kernel_logger(self) -> None:
        result = configure(level=INFO, handlers=[null_handler()])
        assert isinstance(result, KernelLogger)

    def test_configure_no_propagation_default(self) -> None:
        root = configure(level=INFO, handlers=[null_handler()], propagate=False)
        assert root.propagate is False


class TestLoggerEmission:
    def test_info_emitted_to_memory_handler(self) -> None:
        buf = logging.handlers.MemoryHandler(capacity=100, flushLevel=logging.CRITICAL)
        configure(level=DEBUG, handlers=[buf])
        logger = get_logger("kernel.emission.test")
        logger.info("test emission")
        assert any("test emission" in r.getMessage() for r in buf.buffer)

    def test_trace_emitted_when_level_set(self) -> None:
        buf = logging.handlers.MemoryHandler(capacity=100, flushLevel=logging.CRITICAL)
        configure(level=TRACE, handlers=[buf])
        logger = get_logger("kernel.trace.emission")
        logger.trace("trace message")  # type: ignore[attr-defined]
        assert any("trace message" in r.getMessage() for r in buf.buffer)

    def test_trace_not_emitted_when_level_info(self) -> None:
        buf = logging.handlers.MemoryHandler(capacity=100, flushLevel=logging.CRITICAL)
        configure(level=INFO, handlers=[buf])
        logger = get_logger("kernel.trace.suppress")
        logger.trace("should not appear")  # type: ignore[attr-defined]
        assert not any("should not appear" in r.getMessage() for r in buf.buffer)


class TestAddHandler:
    def test_add_handler_attaches_to_logger(self) -> None:
        from kernel.logging.factory import add_handler

        buf = logging.handlers.MemoryHandler(capacity=100, flushLevel=logging.CRITICAL)
        configure(level=DEBUG, handlers=[])
        add_handler(buf, "kernel")
        logger = get_logger("kernel.addhandler.test")
        logger.info("add handler test")
        assert any("add handler test" in r.getMessage() for r in buf.buffer)

    def test_add_handler_default_name(self) -> None:
        from kernel.logging.factory import add_handler

        buf = logging.handlers.MemoryHandler(capacity=100, flushLevel=logging.CRITICAL)
        add_handler(buf)  # should not raise


class TestGetLoggerFallback:
    """Exercise paths that upgrade a plain Logger to a KernelLogger."""

    def test_get_logger_for_non_kernel_namespace(self) -> None:
        # Loggers outside 'kernel.*' may be plain Logger objects.
        # get_logger should still return a KernelLogger.
        logger = get_logger("myapp.component.alpha")
        assert isinstance(logger, KernelLogger)

    def test_configure_with_default_handlers(self) -> None:
        """configure() without explicit handlers must not crash."""
        import io
        import sys

        captured = io.StringIO()
        old_stderr = sys.stderr
        sys.stderr = captured
        try:
            root = configure(level=INFO)
            assert isinstance(root, KernelLogger)
        finally:
            sys.stderr = old_stderr
            # Restore sane handler for subsequent tests.
            configure(
                level=DEBUG,
                handlers=[logging.handlers.MemoryHandler(capacity=10, flushLevel=logging.CRITICAL)],
            )

    def test_configure_capture_warnings(self) -> None:
        root = configure(level=INFO, handlers=[], capture_warnings=True)
        assert isinstance(root, KernelLogger)

    def test_ensure_null_handler_idempotent(self) -> None:
        """_ensure_null_handler() must be safe to call multiple times."""
        from kernel.logging import factory

        # Reset so we can trigger the first-call path.
        original = factory._NULL_HANDLER_INSTALLED  # type: ignore[attr-defined]
        factory._NULL_HANDLER_INSTALLED = False  # type: ignore[attr-defined]
        factory._ensure_null_handler()  # first call  # type: ignore[attr-defined]
        factory._ensure_null_handler()  # second call (idempotent path)  # type: ignore[attr-defined]
        # Restore original state.
        factory._NULL_HANDLER_INSTALLED = original  # type: ignore[attr-defined]

    def test_get_kernel_root_when_plain_logger(self) -> None:
        """_get_kernel_root upgrades a plain Logger to KernelLogger."""
        import logging as _logging

        # Plant a plain Logger in the manager dict to simulate the edge case.
        plain = _logging.Logger("kernel._test_plain_root")
        _logging.Logger.manager.loggerDict["kernel._test_plain_root"] = plain  # type: ignore[assignment]

        # _get_kernel_root is internal; call get_logger on that name instead.
        result = get_logger("kernel._test_plain_root")
        assert isinstance(result, KernelLogger)


import logging.handlers  # noqa: E402 – needed by the test above

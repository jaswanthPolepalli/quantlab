"""Tests for kernel.logging.formatter."""

from __future__ import annotations

import json
import logging

from kernel.logging.context import logging_context
from kernel.logging.formatter import ConsoleFormatter, JSONFormatter, PrettyFormatter


def _make_record(
    msg: str = "hello",
    level: int = logging.INFO,
    name: str = "test.logger",
    exc_info: bool = False,
) -> logging.LogRecord:
    logger = logging.getLogger(name)
    try:
        raise ValueError("test error")
    except ValueError:
        info = __import__("sys").exc_info() if exc_info else None
    record = logger.makeRecord(
        name=name,
        level=level,
        fn="test_formatter.py",
        lno=1,
        msg=msg,
        args=(),
        exc_info=info,
    )
    return record


class TestJSONFormatter:
    def test_output_is_valid_json(self) -> None:
        fmt = JSONFormatter()
        record = _make_record()
        output = fmt.format(record)
        data = json.loads(output)
        assert isinstance(data, dict)

    def test_required_fields_present(self) -> None:
        fmt = JSONFormatter()
        record = _make_record()
        data = json.loads(fmt.format(record))
        for field in ("timestamp", "level", "component", "message"):
            assert field in data, f"Missing field: {field}"

    def test_message_content(self) -> None:
        fmt = JSONFormatter()
        record = _make_record(msg="important message")
        data = json.loads(fmt.format(record))
        assert data["message"] == "important message"

    def test_level_field(self) -> None:
        fmt = JSONFormatter()
        record = _make_record(level=logging.WARNING)
        data = json.loads(fmt.format(record))
        assert data["level"] == "WARNING"

    def test_component_from_logger_name(self) -> None:
        fmt = JSONFormatter()
        record = _make_record(name="kernel.pricing")
        data = json.loads(fmt.format(record))
        assert data["component"] == "kernel.pricing"

    def test_component_from_context_overrides_logger_name(self) -> None:
        fmt = JSONFormatter()
        record = _make_record(name="kernel.other")
        with logging_context(component="override-component"):
            data = json.loads(fmt.format(record))
        assert data["component"] == "override-component"

    def test_correlation_id_from_context(self) -> None:
        fmt = JSONFormatter()
        record = _make_record()
        with logging_context(correlation_id="cid-abc"):
            data = json.loads(fmt.format(record))
        assert data["correlation_id"] == "cid-abc"

    def test_no_correlation_id_outside_context(self) -> None:
        fmt = JSONFormatter()
        record = _make_record()
        data = json.loads(fmt.format(record))
        assert "correlation_id" not in data

    def test_exception_included(self) -> None:
        fmt = JSONFormatter()
        record = _make_record(exc_info=True)
        data = json.loads(fmt.format(record))
        assert "exception" in data
        assert data["exception"]["type"] == "ValueError"
        assert "traceback" in data["exception"]

    def test_duration_ms_included(self) -> None:
        fmt = JSONFormatter()
        record = _make_record()
        record.duration_ms = 42.5  # type: ignore[attr-defined]
        data = json.loads(fmt.format(record))
        assert data["duration_ms"] == 42.5

    def test_metadata_included(self) -> None:
        fmt = JSONFormatter()
        record = _make_record()
        record.metadata = {"key": "value"}  # type: ignore[attr-defined]
        data = json.loads(fmt.format(record))
        assert data["metadata"]["key"] == "value"

    def test_environment_and_version_present(self) -> None:
        fmt = JSONFormatter()
        record = _make_record()
        data = json.loads(fmt.format(record))
        assert "environment" in data
        assert "application_version" in data

    def test_thread_and_process_present(self) -> None:
        fmt = JSONFormatter()
        record = _make_record()
        data = json.loads(fmt.format(record))
        assert "thread" in data
        assert "process" in data

    def test_sort_keys_option(self) -> None:
        fmt = JSONFormatter(sort_keys=True)
        record = _make_record()
        output = fmt.format(record)
        # Should be valid JSON regardless.
        json.loads(output)

    def test_all_context_ids_injected(self) -> None:
        fmt = JSONFormatter()
        record = _make_record()
        with logging_context(
            correlation_id="cid",
            request_id="rid",
            session_id="sid",
            experiment_id="eid",
            strategy_id="stid",
            dataset_id="did",
        ):
            data = json.loads(fmt.format(record))
        assert data["correlation_id"] == "cid"
        assert data["request_id"] == "rid"
        assert data["session_id"] == "sid"
        assert data["experiment_id"] == "eid"
        assert data["strategy_id"] == "stid"
        assert data["dataset_id"] == "did"


class TestPrettyFormatter:
    def test_output_is_indented_json(self) -> None:
        fmt = PrettyFormatter()
        record = _make_record()
        output = fmt.format(record)
        # Indented JSON has newlines.
        assert "\n" in output
        data = json.loads(output)
        assert isinstance(data, dict)

    def test_required_fields_present(self) -> None:
        fmt = PrettyFormatter()
        record = _make_record()
        data = json.loads(fmt.format(record))
        assert "timestamp" in data
        assert "message" in data


class TestConsoleFormatter:
    def test_output_is_string(self) -> None:
        fmt = ConsoleFormatter(use_colour=False)
        record = _make_record()
        output = fmt.format(record)
        assert isinstance(output, str)

    def test_message_in_output(self) -> None:
        fmt = ConsoleFormatter(use_colour=False)
        record = _make_record(msg="console message")
        output = fmt.format(record)
        assert "console message" in output

    def test_level_in_output(self) -> None:
        fmt = ConsoleFormatter(use_colour=False)
        record = _make_record(level=logging.ERROR)
        output = fmt.format(record)
        assert "ERROR" in output

    def test_component_in_output(self) -> None:
        fmt = ConsoleFormatter(use_colour=False)
        record = _make_record(name="kernel.test")
        output = fmt.format(record)
        assert "kernel.test" in output

    def test_correlation_id_appended(self) -> None:
        fmt = ConsoleFormatter(use_colour=False)
        record = _make_record()
        with logging_context(correlation_id="cid-xyz"):
            output = fmt.format(record)
        assert "cid-xyz" in output

    def test_duration_appended(self) -> None:
        fmt = ConsoleFormatter(use_colour=False)
        record = _make_record()
        record.duration_ms = 99.1  # type: ignore[attr-defined]
        output = fmt.format(record)
        assert "99.1" in output

    def test_exception_appended(self) -> None:
        fmt = ConsoleFormatter(use_colour=False)
        record = _make_record(exc_info=True)
        output = fmt.format(record)
        assert "ValueError" in output

    def test_colour_disabled(self) -> None:
        fmt = ConsoleFormatter(use_colour=False)
        record = _make_record()
        output = fmt.format(record)
        assert "\033[" not in output

    def test_colour_enabled(self) -> None:
        fmt = ConsoleFormatter(use_colour=True)
        record = _make_record()
        output = fmt.format(record)
        assert "\033[" in output

    def test_stack_info_appended(self) -> None:
        fmt = ConsoleFormatter(use_colour=False)
        record = _make_record()
        record.stack_info = "Stack:\n  frame 1\n  frame 2"
        output = fmt.format(record)
        assert "Stack:" in output


class TestJSONFormatterEdgeCases:
    def test_stack_info_in_json(self) -> None:
        fmt = JSONFormatter()
        record = _make_record()
        record.stack_info = "Stack:\n  frame 1"
        data = json.loads(fmt.format(record))
        assert "stack_info" in data

    def test_exc_info_none_type_returns_empty(self) -> None:
        """Exercises _format_exception when exc_type is None."""
        fmt = JSONFormatter()
        record = _make_record()
        # Manually set exc_info with all-None tuple.
        record.exc_info = (None, None, None)  # type: ignore[assignment]
        # Should not raise; exc_info present but empty type → exception key
        # should be an empty dict (or absent via the guard in _build_record_dict).
        output = fmt.format(record)
        data = json.loads(output)
        # exception key should either be absent or an empty dict.
        if "exception" in data:
            assert data["exception"] == {}

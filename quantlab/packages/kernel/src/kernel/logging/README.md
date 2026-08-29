# kernel.logging — QuantLab Kernel Logging Module

**Milestone:** M004.2 | **Version:** 1.0.0 | **Status:** Approved

---

## Purpose

`kernel.logging` is the structured logging and observability foundation for the entire QuantLab platform.  It provides a production-grade, framework-agnostic logging subsystem that any kernel consumer can adopt without coupling to a specific web framework, ORM, or infrastructure provider.

Key guarantees:

- Structured JSON output for log aggregation pipelines.
- Human-readable coloured console output for local development.
- Thread-safe (and async-safe) context propagation using `contextvars`.
- Custom `TRACE` level (value 5) below `DEBUG` for fine-grained diagnostics.
- Performance timing decorators and context managers.
- Structured exception logging with full exception chain support.
- Audit, security, and research event hooks without business-logic coupling.
- Zero mandatory dependencies beyond the Python standard library.

---

## Architecture

```
kernel/logging/
├── __init__.py       # Public API surface – re-exports all symbols
├── levels.py         # Custom TRACE level + level-name resolution
├── context.py        # LogContext dataclass + logging_context() CM
├── formatter.py      # JSONFormatter, ConsoleFormatter, PrettyFormatter
├── handlers.py       # Handler factory functions
├── logger.py         # KernelLogger – extended logging.Logger
├── factory.py        # get_logger(), configure()
├── timing.py         # Stopwatch, timed_block(), @timed
├── exceptions.py     # log_exception(), log_current_exception()
└── events.py         # StructuredEvent, AuditEvent, EventSink registry
```

### Dependency graph (no cycles)

```
__init__
  └─ factory ──► logger ──► context, exceptions, events, levels
  └─ formatter ──────────► context, levels
  └─ handlers ──────────► formatter
  └─ timing ────────────► (stdlib only)
  └─ exceptions ────────► (stdlib only)
  └─ events ────────────► (stdlib only)
  └─ context ───────────► (stdlib only)
  └─ levels ────────────► (stdlib only)
```

---

## Quick Start

### Install

The logging module ships inside `quantlab-kernel`.  No extra dependencies
are required for core functionality.

```bash
pip install quantlab-kernel
```

### Minimal usage

```python
from kernel.logging import get_logger

logger = get_logger("myapp.service")
logger.info("Service started")
logger.trace("Fine-grained diagnostic detail")
```

### Configure at application startup

```python
from kernel.logging import configure, console_handler, file_handler
import logging

configure(
    level=logging.INFO,
    handlers=[
        console_handler(use_colour=True),
        file_handler("/var/log/quantlab/kernel.log"),
    ],
)
```

---

## Examples

### Context propagation

```python
from kernel.logging import get_logger, logging_context

logger = get_logger("kernel.api")

with logging_context(
    correlation_id="abc-123",
    request_id="req-456",
    session_id="sess-789",
):
    logger.info("Handling request")  # all three IDs appear in every record
```

### Auto-generated correlation ID

```python
with logging_context(auto_correlation_id=True) as ctx:
    logger.debug("Correlation ID was auto-assigned: %s", ctx.correlation_id)
```

### Nested contexts

```python
with logging_context(correlation_id="outer"):
    logger.info("outer scope")          # correlation_id=outer
    with logging_context(request_id="inner"):
        logger.info("inner scope")      # correlation_id=outer, request_id=inner
    logger.info("back to outer")        # correlation_id=outer
```

### Performance timing — decorator

```python
from kernel.logging import timed, get_logger
import logging

logger = get_logger("kernel.perf")

@timed(logger=logger, level=logging.INFO)
def load_dataset(path: str) -> list:
    ...
```

### Performance timing — context manager

```python
from kernel.logging import timed_block, get_logger
import logging

logger = get_logger("kernel.perf")

with timed_block("compute_features", logger, logging.DEBUG, dataset_id="ds-1"):
    result = compute()
# Emits: "compute_features completed in 42.153 ms"
```

### Stopwatch

```python
from kernel.logging import Stopwatch

sw = Stopwatch().start()
run_heavy_operation()
print(f"Elapsed: {sw.stop():.3f} ms")
```

### Structured exception logging

```python
from kernel.logging import get_logger

logger = get_logger("kernel.exceptions")

try:
    risky_operation()
except Exception as exc:
    logger.exception_structured(exc, "risky_operation failed", component="pricing")
```

```python
from kernel.logging import log_current_exception

try:
    risky_operation()
except Exception:
    log_current_exception(logger, "Caught unexpected error")
```

### Audit events

```python
logger.audit(
    "config.reloaded",
    "Configuration was reloaded",
    action="write",
    resource="kernel.config",
    actor="scheduler",
    outcome="success",
)
```

### Custom event sink

```python
from kernel.logging.events import EventSink, StructuredEvent, register_sink

class DatabaseAuditSink(EventSink):
    def emit(self, event: StructuredEvent) -> None:
        db.insert_audit_record(event.to_dict())

register_sink(DatabaseAuditSink())
```

### JSON formatter (for log pipeline output)

```python
from kernel.logging import configure, json_console_handler

configure(handlers=[json_console_handler(stream="stdout")])
```

Sample JSON output:

```json
{
  "timestamp": "2025-01-15T10:30:00.123456+00:00",
  "level": "INFO",
  "component": "kernel.config",
  "message": "Configuration loaded",
  "correlation_id": "abc-123",
  "request_id": "req-456",
  "environment": "production",
  "application_version": "1.0.0",
  "thread": 140234567,
  "process": 12345
}
```

---

## Log Levels

| Level    | Value | Usage |
|----------|-------|-------|
| TRACE    | 5     | Extremely fine-grained diagnostics |
| DEBUG    | 10    | Developer diagnostics |
| INFO     | 20    | Normal operational events |
| WARNING  | 30    | Unexpected but recoverable situations |
| ERROR    | 40    | Errors that require attention |
| CRITICAL | 50    | System-wide failure / immediate action required |

---

## Formatters

| Class | Output | Best for |
|-------|--------|----------|
| `JSONFormatter` | Newline-delimited JSON | Log pipelines (Loki, Elastic, Cloud Logging) |
| `ConsoleFormatter` | Coloured human-readable text | Local development, TTY output |
| `PrettyFormatter` | Indented JSON | Debugging, human review of structured logs |

---

## Handlers

| Factory function | Handler type | Notes |
|-----------------|-------------|-------|
| `console_handler()` | `StreamHandler` | Auto-detects TTY for colour |
| `json_console_handler()` | `StreamHandler` | Always JSON, suitable for pipelines |
| `file_handler()` | `FileHandler` | Plain file, JSON by default |
| `rotating_handler()` | `RotatingFileHandler` | Size-based rotation |
| `memory_handler()` | `MemoryHandler` | In-memory buffer, ideal for testing |
| `null_handler()` | `NullHandler` | Library default (silent) |

---

## Thread Safety

Context propagation uses `contextvars.ContextVar` which provides native isolation per OS thread, `asyncio` task, and `concurrent.futures` executor.  Each context has its own `LogContext` snapshot that cannot bleed into sibling threads or coroutines.

The global logger registry (Python's `logging.Manager`) and the event sink registry (`_sinks` list) are both guarded by `threading.Lock` instances.

---

## Best Practices

1. **Always use `get_logger(__name__)` or `get_logger("package.module")`** – never instantiate `KernelLogger` directly.
2. **Call `configure()` once at application startup** – not in library code.
3. **Use `logging_context()` at the outermost boundary** (request handler, CLI entrypoint, task worker) so all nested calls inherit the context.
4. **Prefer `logger.exception_structured()` over bare `logger.exception()`** for richer exception metadata.
5. **Register `EventSink` instances before the application starts handling requests** to avoid losing early audit events.
6. **Never log secrets, PII, or credentials** – use placeholders (`user_id=<redacted>`).
7. **Set `NO_COLOR=1`** in CI environments to suppress ANSI codes in captured output.

---

## Performance Considerations

- `LogContext.to_dict()` is called on every formatted record; keep `extra` dictionaries small.
- `@timed` and `timed_block` use `time.perf_counter()` – sub-microsecond overhead.
- `JSONFormatter` serialises with `json.dumps(default=str)` which handles non-serialisable values gracefully at the cost of string conversion.
- For very high-throughput services, prefer `memory_handler` with a downstream target to batch writes.
- Logger instances are cached by name – `get_logger()` is safe to call per-request.

---

## Future Extensions

The public API is designed to be stable as new backends are added:

| Backend | Integration point |
|---------|------------------|
| OpenTelemetry | Custom `EventSink` + `logging.Handler` exporter |
| Loki | Custom `logging.Handler` (push API) |
| Elasticsearch | Custom `logging.Handler` |
| Cloud Logging | Replace `file_handler` / `console_handler` with GCP handler |
| Async logging | Wrap handlers in `QueueHandler` + `QueueListener` |

None of these require changes to `get_logger`, `logging_context`, or `timed`.

---

## Testing

```bash
cd packages/kernel
pytest tests/logging/ -v --cov=kernel.logging --cov-report=term-missing
```

Coverage target: **≥ 95%** (current: **98.5%**)

Test modules:

| File | Coverage area |
|------|--------------|
| `test_levels.py` | Level constants, resolve, name lookup |
| `test_context.py` | LogContext, logging_context, thread isolation |
| `test_formatter.py` | JSON, Console, Pretty formatters |
| `test_handlers.py` | All handler factories |
| `test_factory.py` | get_logger, configure, add_handler |
| `test_timing.py` | Stopwatch, timed_block, @timed |
| `test_exceptions.py` | log_exception, log_current_exception, chain traversal |
| `test_events.py` | StructuredEvent subtypes, sink registry |
| `test_logger.py` | KernelLogger methods, context injection, audit |

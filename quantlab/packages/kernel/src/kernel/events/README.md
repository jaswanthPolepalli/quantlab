# QuantLab Kernel — Event Framework

**Module:** `kernel.events`  
**Version:** 1.0.0  
**Milestone:** M004.3 — Kernel Event Framework  
**Status:** Production-ready

---

## Purpose

The QuantLab Kernel Event Framework is the **synchronous, in-process communication backbone** for the entire QuantLab platform.  Every package publishes and subscribes to events through this single, stable API.

It is intentionally **not** a distributed message broker, not Kafka, and not RabbitMQ. It is a lightweight, thread-safe, zero-dependency event bus designed for:

- Strict, compile-time typing
- Predictable synchronous dispatch
- Composable middleware pipelines
- Extensibility toward async dispatch without breaking consumers

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      Public API                         │
│   kernel.events  (Event, EventDispatcher, …)            │
└───────────────────────┬─────────────────────────────────┘
                        │
          ┌─────────────▼────────────┐
          │      EventDispatcher     │  ← thread-safe central hub
          │  subscribe / publish     │
          └──────┬──────────┬────────┘
                 │          │
    ┌────────────▼──┐  ┌────▼────────────┐
    │  Middleware   │  │ SubscriptionReg. │
    │  Pipeline     │  │ (priority sort)  │
    └────────┬──────┘  └────┬────────────┘
             │               │
    ┌────────▼───────────────▼───────┐
    │   _dispatch_to_subscribers()   │  ← in-priority order
    └────────────────┬───────────────┘
                     │
          ┌──────────▼──────────┐
          │    EventHistory     │  ← bounded ring buffer
          │    EventDiagnostics │  ← counters & averages
          └─────────────────────┘
```

### Module map

| Module | Responsibility |
|--------|---------------|
| `base.py` | `Event` model — immutable, strongly typed, Pydantic v2 |
| `priority.py` | `EventPriority` IntEnum (CRITICAL → MONITOR) |
| `exceptions.py` | `EventException`, `SubscriberException`, `DispatchException`, `RegistrationException` |
| `filter.py` | Filter factories (`by_event_type`, `by_source`, …) and combinators |
| `subscriber.py` | `Subscription` dataclass; wildcard/exact type matching |
| `registry.py` | `SubscriptionRegistry` — O(1) register, thread-safe lookup |
| `middleware.py` | `Middleware` ABC + `build_pipeline` + built-in middleware |
| `history.py` | `EventHistory` — bounded ring buffer, O(1) `last()` |
| `diagnostics.py` | `EventDiagnostics` — counters, rolling average dispatch time |
| `dispatcher.py` | `EventDispatcher` — public dispatch hub |
| `publisher.py` | `EventPublisher` — convenience mixin for producers |
| `__init__.py` | Flat public API surface |

---

## Event Lifecycle

```
publish(event)
      │
      ▼
record_published()                         ← diagnostics
      │
      ▼
build_pipeline(middleware_list, terminal)
      │
      ▼
  mw[0].process(event, next)
      │ may enrich metadata or reject (return None)
      ▼
  mw[1].process(event, next)
      │ ...
      ▼
  terminal:  _dispatch_to_subscribers(event)
      │
      ├── matching subscriptions (sorted by priority desc)
      │       subscriber[0].callback(event)   ← CRITICAL first
      │       subscriber[1].callback(event)
      │       …
      │
      ▼
record_dispatch_time(ns)                   ← diagnostics
      │
      ▼
history.append(final_event)
      │
      ▼
return final_event
```

---

## Public API

### Quick start

```python
from kernel.events import Event, EventDispatcher

dispatcher = EventDispatcher()

# Subscribe
dispatcher.subscribe("system.*", lambda e: print(e.event_type))

# Publish
dispatcher.publish(Event(event_type="system.startup", source="kernel"))
```

### `Event`

```python
event = Event(
    event_type="domain.order.created",   # required, dot-separated
    source="order-service",               # required
    payload={"order_id": "X1"},
    metadata={"env": "prod"},
    correlation_id="...",                 # auto UUID if omitted
    causation_id="...",                   # None for root events
    version="1.0.0",
)
```

All fields are immutable after construction (`model_config = {"frozen": True}`).

### `EventDispatcher`

```python
dispatcher = EventDispatcher(
    history_size=1_000,                  # default
    raise_on_subscriber_error=False,     # swallow errors by default
)

sub = dispatcher.subscribe(
    "system.*",
    callback,
    priority=EventPriority.HIGH,
    filter=by_source("kernel"),
)

dispatcher.unsubscribe(sub.subscription_id)
dispatcher.publish(event)
dispatcher.clear()                       # remove all subscriptions

diag = dispatcher.diagnostics()          # DiagnosticsSnapshot
history = dispatcher.history             # EventHistory
```

### `EventPriority`

```python
from kernel.events import EventPriority

# CRITICAL=1000  HIGH=750  NORMAL=500  LOW=250  MONITOR=100
dispatcher.subscribe("*", cb, priority=EventPriority.HIGH)
```

### Wildcard subscriptions

| Pattern | Matches |
|---------|---------|
| `"system.startup"` | Exact match only |
| `"system.*"` | `system`, `system.startup`, `system.subsystem.event` |
| `"*"` | Every event type |

### Filtering

```python
from kernel.events import by_source, by_event_type, by_metadata_key, all_of

dispatcher.subscribe(
    "*",
    callback,
    filter=all_of(by_source("kernel"), by_metadata_key("env", "prod")),
)
```

Built-in filters: `by_event_type`, `by_source`, `by_metadata_key`, `by_priority`, `by_category`  
Combinators: `all_of`, `any_of`, `negate`

### Middleware

```python
from kernel.events import MetadataMiddleware, TimingMiddleware

dispatcher.add_middleware(MetadataMiddleware(framework="quantlab"))
dispatcher.add_middleware(TimingMiddleware())
```

Built-in middleware:

| Class | Effect |
|-------|--------|
| `TimingMiddleware` | Injects `_dispatch_duration_ns` into event metadata |
| `MetadataMiddleware` | Merges fixed key/values into every event |
| `RejectingMiddleware` | Drops events matching a predicate |
| `LoggingMiddleware` | Logs before/after dispatch via any callable |

**Custom middleware:**

```python
from kernel.events import Middleware, NextHandler, Event

class MyMiddleware(Middleware):
    def process(self, event: Event, next_handler: NextHandler) -> Event | None:
        enriched = event.with_metadata(traced=True)
        return next_handler(enriched)   # forward; return None to reject
```

> Middleware **must not** modify `event.payload`.

### Event history

```python
h = dispatcher.history

h.last()                              # most recent event – O(1)
h.all()                               # chronological list – O(N)
h.filter(lambda e: e.source == "x")  # predicate filter – O(N)
h.clear()
len(h)
```

### Diagnostics

```python
snap = dispatcher.diagnostics()

snap.subscriber_count          # int
snap.published_count           # int
snap.dispatch_failures         # int
snap.average_dispatch_time_ns  # float
snap.registered_event_types    # set[str]
```

### `EventPublisher` mixin

```python
from kernel.events import EventPublisher, EventDispatcher

class OrderService(EventPublisher):
    def create_order(self, order_id: str) -> None:
        self.publish(
            "domain.order.created",
            payload={"order_id": order_id},
            metadata={"region": "us-east"},
        )

svc = OrderService(EventDispatcher(), source="order-service")
svc.create_order("X1")
```

---

## Examples

### End-to-end scenario

```python
from kernel.events import (
    Event, EventDispatcher, EventPriority,
    MetadataMiddleware, TimingMiddleware,
    by_source, all_of,
)

dispatcher = EventDispatcher(history_size=500)
dispatcher.add_middleware(MetadataMiddleware(env="prod"))
dispatcher.add_middleware(TimingMiddleware())

def on_startup(event: Event) -> None:
    print(f"[CRITICAL] system started: {event.event_id}")

def audit_log(event: Event) -> None:
    print(f"[AUDIT] {event.event_type} from {event.source}")

dispatcher.subscribe("system.*", on_startup, priority=EventPriority.CRITICAL)
dispatcher.subscribe("*", audit_log, priority=EventPriority.MONITOR,
                     filter=all_of(by_source("kernel")))

event = Event(event_type="system.startup", source="kernel")
dispatcher.publish(event)

diag = dispatcher.diagnostics()
print(f"Published: {diag.published_count}, avg {diag.average_dispatch_time_ns:.0f} ns")
```

### Causal chain

```python
root = Event(event_type="domain.payment.initiated", source="payment-svc")
child = Event(
    event_type="domain.payment.processing",
    source="payment-svc",
    correlation_id=root.correlation_id,
    causation_id=root.event_id,
)
```

---

## Best Practices

1. **One dispatcher per process** — share a single `EventDispatcher` instance via dependency injection or a service locator.
2. **Keep subscribers fast** — subscribers run synchronously on the publisher's thread. Offload heavy I/O to a worker queue if needed.
3. **Do not modify payload in middleware** — middleware may enrich `metadata` only.
4. **Use `EventPublisher`** for components that emit many events — it reduces boilerplate.
5. **Unsubscribe on cleanup** — call `dispatcher.unsubscribe(sub.subscription_id)` when a component shuts down.
6. **Filter at subscription time** — use the `filter` parameter rather than filtering inside callbacks.
7. **Correlation IDs** — always pass the same `correlation_id` across events in a workflow to enable tracing.

---

## Performance Notes

**Target:** < 1 ms publish latency for 100 subscribers on a modern development machine.

**Methodology (documented in `tests/events/test_thread_safety.py`):**
- 100 no-op subscribers registered to `"*"`
- 200 publish calls timed with `time.perf_counter()`
- Mean latency asserted < 3 ms (generous CI ceiling; local target is < 1 ms)

**Key design choices for performance:**
- Subscription lookup is O(S) where S = subscriptions. In-process event buses rarely exceed a few hundred subscriptions.
- The only heap allocation per dispatch is the `list[Subscription]` slice returned by `matching()`.
- The middleware pipeline is composed once per publish call from a snapshot list; no lock is held during subscriber invocation.
- History uses `collections.deque(maxlen=N)` — O(1) append and eviction.

---

## Thread Safety

| Component | Mechanism |
|-----------|-----------|
| `SubscriptionRegistry` | `threading.RLock` on all mutations and reads |
| `EventHistory` | `threading.Lock` on all mutations and reads |
| `EventDiagnostics` | `threading.Lock` on all counters |
| `EventDispatcher` | `threading.RLock` for middleware snapshot |

Subscribers are invoked outside all locks. This means subscriber callbacks may safely call back into the dispatcher (subscribe/publish) without deadlocking.

---

## Future Async Design

The current API is deliberately **async-ready** without being async:

- `publish()` returns the event synchronously; a future `async_publish()` coroutine can share the same call site by accepting an `asyncio.AbstractEventLoop` parameter.
- The `Middleware` ABC's `process()` signature can be overloaded with an `async def process_async()` without breaking synchronous consumers.
- The `SubscriberCallback` type alias (`Callable[[Event], None]`) maps directly to `Callable[[Event], Awaitable[None]]` for async variants.
- `EventHistory` and `EventDiagnostics` are already lock-protected and require no changes for async use.

A future `AsyncEventDispatcher` can inherit from or delegate to `EventDispatcher`, keeping the public API identical.

---

## Exceptions

| Exception | When raised |
|-----------|-------------|
| `EventException` | Base class — not raised directly |
| `SubscriberException` | A subscriber callback raises during dispatch |
| `DispatchException` | Middleware pipeline itself raises |
| `RegistrationException` | Duplicate callback registration or invalid arguments |

# QuantLab Experiment Engine

**Package:** `quantlab-experiment-engine`  
**Version:** `1.0.0`  
**Milestone:** M006 – EPIC-002 Research Platform

---

## Purpose

The Experiment Engine is the **scientific core** of the QuantLab research platform.

It provides infrastructure to:

- Define hypotheses with explicit assumptions and success criteria
- Register experiments with pinned dataset, feature, configuration, and code versions
- Execute experiments with full lifecycle management
- Capture execution statistics and environment metadata automatically
- Record reproducible artifacts for every experiment run
- Publish lifecycle events through the kernel event bus
- Generate structured Markdown summaries

> **This package contains no trading logic, optimization, backtesting, machine learning, or statistical analysis.**  
> It is infrastructure only.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                      Experiment Engine                              │
│                                                                     │
│  ┌────────────┐   ┌────────────────┐   ┌──────────────────────┐   │
│  │ Hypothesis  │   │  Experiment    │   │  ExperimentResult    │   │
│  │  (domain)  │──▶│  (domain)      │──▶│  (domain)            │   │
│  └────────────┘   └────────────────┘   └──────────────────────┘   │
│                          │                        ▲                 │
│                          ▼                        │                 │
│                  ┌──────────────────┐             │                 │
│                  │ ExperimentRunner │─────────────┘                 │
│                  └──────┬───────────┘                              │
│                         │                                           │
│              ┌──────────┼──────────────┐                           │
│              ▼          ▼              ▼                           │
│  ┌──────────────┐ ┌──────────┐ ┌──────────────┐                   │
│  │  Registry    │ │  Events  │ │  Artifacts   │                   │
│  │  (O(1) ops) │ │ (kernel) │ │  (capture)   │                   │
│  └──────────────┘ └──────────┘ └──────────────┘                   │
│                                        │                            │
│                              ┌─────────▼────────┐                  │
│                              │ SummaryGenerator │                  │
│                              │  (Markdown)      │                  │
│                              └──────────────────┘                  │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  Kernel Dependencies (reused, not duplicated)               │   │
│  │  kernel.config │ kernel.logging │ kernel.events             │   │
│  └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

### Module Map

| Module             | Responsibility                                           |
|--------------------|----------------------------------------------------------|
| `hypothesis.py`    | Immutable hypothesis domain model                        |
| `experiment.py`    | Immutable experiment domain model                        |
| `status.py`        | Status enum and transition validation                    |
| `registry.py`      | Thread-safe O(1) experiment store                        |
| `runner.py`        | Lifecycle orchestration, event publication               |
| `result.py`        | Immutable execution result model                         |
| `artifacts.py`     | Reproducibility artifact capture                         |
| `metadata.py`      | Environment metadata snapshot                            |
| `summary.py`       | Markdown summary generation (<50ms)                      |
| `exceptions.py`    | Typed exception hierarchy                                |
| `version.py`       | Package version constant                                 |

---

## Experiment Lifecycle

```
CREATED ──▶ REGISTERED ──▶ QUEUED ──▶ RUNNING ──▶ COMPLETED
                │                        │
                │                        ▼
                └──────────────────▶ CANCELLED ◀──── RUNNING
                                                          │
                                                          ▼
                                                        FAILED
```

All transitions are validated. Illegal transitions raise `InvalidStatusTransitionException`.

---

## Events Published

| Event Type               | Trigger                                        |
|--------------------------|------------------------------------------------|
| `experiment.started`     | Experiment transitions to RUNNING              |
| `experiment.completed`   | Experiment transitions to COMPLETED            |
| `experiment.failed`      | Experiment transitions to FAILED               |
| `experiment.cancelled`   | Experiment transitions to CANCELLED            |

All events are published through `kernel.events.EventDispatcher`.

---

## Artifacts Captured Automatically

Every experiment run produces an `ExperimentArtifact` recording:

| Field                      | Description                                  |
|----------------------------|----------------------------------------------|
| `configuration_version`    | Pinned configuration version                 |
| `dataset_version`          | Pinned dataset version                       |
| `feature_versions`         | Per-feature version map                      |
| `git_commit`               | Code commit hash at definition time          |
| `execution_timestamp`      | UTC timestamp when execution started         |
| `execution_duration_seconds` | Wall-clock duration in seconds             |
| `parameters`               | Full experiment parameter dict               |
| `random_seed`              | RNG seed used                                |
| `environment`              | Python version, OS, machine, hostname        |

---

## Installation

```bash
pip install -e packages/experiment-engine
```

Requires `quantlab-kernel` on the Python path.

---

## Quick Start

```python
from kernel.events import EventDispatcher
from quantlab_experiments import (
    Experiment,
    ExperimentRegistry,
    ExperimentRunner,
    Hypothesis,
    generate_summary,
)

# Infrastructure setup
dispatcher = EventDispatcher()
registry = ExperimentRegistry()
runner = ExperimentRunner(registry, dispatcher)

# Define a hypothesis
hypothesis = Hypothesis(
    title="SMA crossover outperforms buy-and-hold in trending markets",
    description=(
        "A 20/50 SMA crossover strategy generates superior risk-adjusted returns "
        "compared to a passive buy-and-hold strategy in trending market regimes."
    ),
    author="researcher@quantlab.io",
    tags=["sma", "crossover", "trending"],
    assumptions=[
        "Markets exhibit persistence over 20-50 bar windows.",
        "Transaction costs are below 5bps.",
    ],
    expected_outcomes=["Sharpe ratio improvement over baseline."],
    success_criteria=["Sharpe ratio > 1.0", "Max drawdown < 15%"],
)

# Define an experiment
experiment = Experiment(
    hypothesis_id=hypothesis.id,
    name="SMA-Crossover-v1",
    description="Controlled SMA 20/50 crossover experiment on SPY daily data.",
    dataset_version="spy-daily-v2.1",
    feature_versions={"sma_20": "1.0.0", "sma_50": "1.0.0"},
    configuration_version="cfg-research-1.0.0",
    git_commit="abc1234def5678",
    parameters={"window_fast": 20, "window_slow": 50, "threshold": 0.0},
    random_seed=42,
)

# Register
registered = registry.register(experiment)

# Execute
def research_function(exp: Experiment) -> dict[str, float]:
    # Researcher implements experiment logic here.
    # Return metric name → float value mapping.
    return {
        "sharpe_ratio": 1.42,
        "max_drawdown": -0.08,
        "total_return": 0.23,
        "win_rate": 0.54,
    }

result = runner.run(experiment.experiment_id, research_function)

# Generate summary
print(generate_summary(experiment, result, hypothesis=hypothesis))
```

---

## Cancelling and Resuming

```python
# Cancel a registered or running experiment
runner.cancel(experiment.experiment_id, reason="Parameters revised.")

# Resume (re-runs with the same parameters under a new ID)
cancelled = registry.get(experiment.experiment_id)
result = runner.resume(cancelled, research_function)
```

---

## Registry Operations

```python
# O(1) lookup
exp = registry.get(experiment_id)

# Filtered listing
completed = registry.list(filter_fn=lambda e: e.status.value == "COMPLETED")

# Substring / equality search
sma_experiments = registry.search(name="SMA")
v2_experiments = registry.search(dataset_version="v2.1")

# Delete
registry.delete(experiment_id)
```

---

## Event Subscription

```python
from kernel.events import EventDispatcher

dispatcher = EventDispatcher()

def on_completed(event):
    print(f"Completed: {event.metadata['experiment_name']}")

dispatcher.subscribe("experiment.completed", on_completed)
```

---

## Public API

### Domain Models
- `Hypothesis` – Research hypothesis (immutable)
- `Experiment` – Research experiment definition (immutable)
- `ExperimentResult` – Execution outcome (immutable)
- `ExperimentArtifact` – Reproducibility record (immutable)
- `EnvironmentMetadata` – Execution environment snapshot (immutable)

### Infrastructure
- `ExperimentRegistry` – Thread-safe experiment store
- `ExperimentRunner` – Lifecycle orchestrator
- `SummaryGenerator` – Markdown report generator
- `generate_summary()` – Module-level summary convenience function

### Status
- `ExperimentStatus` – Lifecycle status enum (StrEnum)
- `validate_transition()` – Assert a status transition is legal
- `allowed_transitions()` – Query reachable statuses

### Exceptions
- `ExperimentEngineException` – Base exception
- `ExperimentAlreadyExistsException`
- `ExperimentNotFoundException`
- `InvalidExperimentException`
- `InvalidStatusTransitionException`
- `RunnerException`
- `ExperimentAlreadyRunningException`
- `ExperimentCancelledException`
- `ArtifactException`

---

## Future Extensions

The current implementation is synchronous and in-memory. The public API is
designed to support the following extensions without breaking callers:

| Extension                         | Notes                                                    |
|-----------------------------------|----------------------------------------------------------|
| Async runner                      | `async def run()` on a new `AsyncExperimentRunner`       |
| Persistent registry               | Swap `ExperimentRegistry` for a DB-backed implementation |
| Distributed artifact storage      | Extend `ExperimentArtifact` with a storage URI           |
| Experiment queuing                | Add a queue backend behind the QUEUED status             |
| Remote event bus                  | Replace `EventDispatcher` with a broker-backed publisher |
| Experiment comparison             | Compare multiple `ExperimentResult` objects              |

---

## Scientific Design Principles

1. **Immutability** – Domain models are frozen after construction. Status updates produce new instances, preserving the full history.
2. **Traceability** – Every artifact records the exact code version (`git_commit`), data version, configuration version, and environment.
3. **Reproducibility** – `random_seed` is a first-class citizen. All version pins are mandatory.
4. **Separation of concerns** – The engine records and orchestrates; it does not analyse, optimise, or trade.
5. **Event-driven** – All lifecycle transitions emit events through `kernel.events` enabling decoupled observers.
6. **Typed and validated** – All models use Pydantic v2 with strict typing. Invalid states cannot be constructed.
7. **Zero duplication** – Logging, configuration, and event infrastructure are inherited exclusively from `kernel`.

---

## Testing

```bash
cd packages/experiment-engine
pytest tests/ --cov=quantlab_experiments --cov-report=term-missing --cov-fail-under=95
```

Coverage target: **≥95%**

---

## License

Proprietary – QuantLab Team

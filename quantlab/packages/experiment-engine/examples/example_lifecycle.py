"""
QuantLab Experiment Engine – Complete Lifecycle Example
=======================================================

Demonstrates the full experiment lifecycle:
  1. Define a Hypothesis
  2. Define an Experiment
  3. Register it
  4. Subscribe to lifecycle events
  5. Run the experiment
  6. Inspect the result and artifact
  7. Generate a Markdown summary
  8. Cancel an experiment
  9. Resume a cancelled experiment

Run with:
    python examples/example_lifecycle.py
"""

from __future__ import annotations

from kernel.events import Event, EventDispatcher
from quantlab_experiments import (
    Experiment,
    ExperimentRegistry,
    ExperimentRunner,
    ExperimentStatus,
    Hypothesis,
    generate_summary,
)

# ─── Infrastructure Setup ──────────────────────────────────────────────────────

dispatcher = EventDispatcher()
registry = ExperimentRegistry()
runner = ExperimentRunner(registry, dispatcher)

# ─── Event Subscription ────────────────────────────────────────────────────────

published_events: list[Event] = []


def on_any_event(event: Event) -> None:
    published_events.append(event)
    print(f"  [EVENT] {event.event_type} — {event.metadata.get('experiment_name', '?')}")


dispatcher.subscribe("*", on_any_event)

# ─── 1. Define Hypothesis ──────────────────────────────────────────────────────

print("\n=== 1. Define Hypothesis ===")

hypothesis = Hypothesis(
    title="SMA 20/50 Crossover Outperforms Buy-and-Hold in Trending Markets",
    description=(
        "A simple moving average crossover strategy using 20-bar and 50-bar windows "
        "generates superior risk-adjusted returns compared to a passive buy-and-hold "
        "strategy during trending market regimes, assuming daily rebalancing."
    ),
    author="alice@quantlab.io",
    tags=["sma", "crossover", "trending", "daily"],
    assumptions=[
        "Markets exhibit momentum persistence over 20–50 bar windows.",
        "Transaction costs are below 5 basis points per trade.",
        "Daily OHLCV data is free of survivorship bias.",
    ],
    expected_outcomes=[
        "Positive Sharpe ratio improvement over buy-and-hold baseline.",
        "Maximum drawdown remains below 15%.",
    ],
    success_criteria=[
        "Sharpe ratio > 1.0",
        "Maximum drawdown < 15%",
        "Win rate > 50%",
    ],
)

print(f"  Hypothesis ID : {hypothesis.id}")
print(f"  Title         : {hypothesis.title}")
print(f"  Author        : {hypothesis.author}")
print(f"  Tags          : {list(hypothesis.tags)}")

# ─── 2. Define Experiment ─────────────────────────────────────────────────────

print("\n=== 2. Define Experiment ===")

experiment = Experiment(
    hypothesis_id=hypothesis.id,
    name="SMA-Crossover-SPY-Daily-v1",
    description="Controlled SMA 20/50 crossover experiment on SPY daily data, 2010–2023.",
    dataset_version="spy-daily-v2.1-2023",
    feature_versions={
        "sma_20": "1.0.0",
        "sma_50": "1.0.0",
        "returns": "1.0.0",
    },
    configuration_version="cfg-research-1.0.0",
    git_commit="deadbeef1234abcd5678",
    parameters={
        "window_fast": 20,
        "window_slow": 50,
        "entry_threshold": 0.0,
        "exit_threshold": 0.0,
        "commission_bps": 2.5,
    },
    random_seed=42,
)

print(f"  Experiment ID : {experiment.experiment_id}")
print(f"  Name          : {experiment.name}")
print(f"  Status        : {experiment.status.value}")
print(f"  Dataset       : {experiment.dataset_version}")
print(f"  Git Commit    : {experiment.git_commit}")

# ─── 3. Register ──────────────────────────────────────────────────────────────

print("\n=== 3. Register Experiment ===")
registered = registry.register(experiment)
print(f"  Status after register : {registered.status.value}")
print(f"  Registry size         : {len(registry)}")

# ─── 4. Define Experiment Function ────────────────────────────────────────────

print("\n=== 4. Define Experiment Function ===")


def research_function(exp: Experiment) -> dict[str, float]:
    """
    Simulate an SMA crossover backtest.

    In a real experiment this would call the data loader, feature engine,
    and signal generator.  Here we return representative metrics directly
    to keep the example self-contained.
    """
    return {
        "sharpe_ratio": 1.42,
        "sortino_ratio": 1.89,
        "max_drawdown": -0.078,
        "total_return": 0.231,
        "win_rate": 0.542,
        "profit_factor": 1.38,
        "num_trades": 187,
    }


print("  Experiment function defined (research_function).")

# ─── 5. Run ───────────────────────────────────────────────────────────────────

print("\n=== 5. Run Experiment ===")

result = runner.run(
    experiment.experiment_id,
    research_function,
    notes=[
        "Baseline run without parameter optimisation.",
        "Commission model: fixed 2.5bps per trade.",
    ],
)

print(f"  Result status   : {result.status.value}")
print(f"  Duration        : {result.duration:.4f}s")
print(f"  Metrics         : {dict(result.metrics)}")
print(f"  Artifacts       : {len(result.artifacts)}")
print(f"  Notes           : {list(result.notes)}")
print(f"  Events published: {len(published_events)}")

# ─── 6. Inspect Artifact ─────────────────────────────────────────────────────

print("\n=== 6. Inspect Reproducibility Artifact ===")

artifact = result.artifacts[0]
print(f"  Experiment ID      : {artifact.experiment_id}")
print(f"  Git Commit         : {artifact.git_commit}")
print(f"  Dataset Version    : {artifact.dataset_version}")
print(f"  Configuration Ver  : {artifact.configuration_version}")
print(f"  Feature Versions   : {dict(artifact.feature_versions)}")
print(f"  Random Seed        : {artifact.random_seed}")
print(f"  Execution Time     : {artifact.execution_timestamp.isoformat()}")
print(f"  Duration           : {artifact.execution_duration_seconds:.6f}s")
print(f"  Python Version     : {artifact.environment.python_version.split()[0]}")
print(f"  OS                 : {artifact.environment.platform_system}")
print(f"  Machine            : {artifact.environment.platform_machine}")

# ─── 7. Registry State ────────────────────────────────────────────────────────

print("\n=== 7. Registry State ===")

final_exp = registry.get(experiment.experiment_id)
print(f"  Final Status in Registry : {final_exp.status.value}")

completed_list = registry.list(filter_fn=lambda e: e.status == ExperimentStatus.COMPLETED)
print(f"  Completed experiments    : {len(completed_list)}")

search_results = registry.search(name="SMA-Crossover")
print(f"  Search by name 'SMA-Crossover': {len(search_results)} result(s)")

# ─── 8. Cancel a Second Experiment ───────────────────────────────────────────

print("\n=== 8. Cancel an Experiment ===")

experiment_b = Experiment(
    hypothesis_id=hypothesis.id,
    name="SMA-Crossover-SPY-Daily-v2",
    description="Alternative parameters – will be cancelled.",
    dataset_version="spy-daily-v2.1-2023",
    configuration_version="cfg-research-1.0.0",
    git_commit="deadbeef1234abcd5678",
    parameters={"window_fast": 10, "window_slow": 30},
    random_seed=99,
)
registry.register(experiment_b)
cancelled_exp = runner.cancel(experiment_b.experiment_id, reason="Parameters deemed unreasonable.")
print(f"  Cancelled experiment status: {cancelled_exp.status.value}")

# ─── 9. Resume ────────────────────────────────────────────────────────────────

print("\n=== 9. Resume Cancelled Experiment ===")

cancelled_stored = registry.get(cancelled_exp.experiment_id)
resumed_result = runner.resume(cancelled_stored, research_function, notes=["Resumed after review."])
print(f"  Resumed result status : {resumed_result.status.value}")
print(f"  New experiment ID     : {resumed_result.experiment_id}")
print(f"  Registry size now     : {len(registry)}")

# ─── 10. Generate Summary ─────────────────────────────────────────────────────

print("\n=== 10. Generate Markdown Summary ===\n")

summary = generate_summary(experiment, result, hypothesis=hypothesis)
print(summary)

print(f"\n{'='*60}")
print(f"Total events published : {len(published_events)}")
event_types = [e.event_type for e in published_events]
for et in sorted(set(event_types)):
    print(f"  {et}: {event_types.count(et)}")

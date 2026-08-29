# QuantLab Research Workspace

**Milestone M009 · Package `quantlab-research-workspace` · v1.0.0**

---

## Overview

The **Research Workspace** is the researcher-facing orchestration layer of the
QuantLab platform.  It wires together four existing infrastructure packages into
a single, repeatable **scientific workflow**:

```
Hypothesis
    ↓  create_hypothesis()
Experiment
    ↓  create_experiment()
    ↓  execute_experiment()
Evidence
    ↓  store_evidence()
Validation
    ↓  run_validation()
Research Report
       generate_report()
```

The workspace contains **no business logic of its own**.  Every capability is
pure orchestration; all domain rules live in the delegated packages.

---

## Package Dependencies

| Package | Role |
|---------|------|
| `quantlab-kernel` | Event dispatcher · structured logging |
| `quantlab-experiment-engine` | `Hypothesis`, `Experiment`, `ExperimentRunner`, `ExperimentRegistry` |
| `quantlab-evidence-store` | `Evidence`, `EvidenceStore` |
| `quantlab-validation-engine` | `Validation`, `ValidationRegistry`, `ValidationRequest`, `ValidationResult` |

---

## Installation

```bash
# From the monorepo root
pip install -e packages/research-workspace \
            -e packages/kernel \
            -e packages/experiment-engine \
            -e packages/evidence-store \
            -e packages/validation-engine
```

---

## Quick Start

```python
from quantlab_research import ResearchWorkspace
from quantlab_validation.validation_request import ValidationType

workspace = ResearchWorkspace("/tmp/evidence")

# 1. Create a hypothesis
hypothesis = workspace.create_hypothesis(
    title="SMA crossover outperforms buy-and-hold",
    description="20/50 day SMA crossover on SPY daily data.",
    author="researcher@quantlab.io",
    expected_outcomes=["Sharpe > 1.0"],
    success_criteria=["Sharpe ratio >= 1.0", "Max drawdown <= 15%"],
)

# 2. Register an experiment
experiment = workspace.create_experiment(
    hypothesis_id=hypothesis.id,
    name="SMA-Crossover-v1",
    description="Controlled SMA crossover experiment.",
    dataset_version="SPY-daily-v2",
    configuration_version="cfg-1.0",
    git_commit="abc1234",
    parameters={"fast_window": 20, "slow_window": 50},
)

# 3. Execute it
def run_fn(exp):
    return {"sharpe_ratio": 1.42, "max_drawdown": -0.08}

result = workspace.execute_experiment(experiment.experiment_id, run_fn)

# 4. Store evidence
evidence = workspace.store_evidence(
    experiment.experiment_id,
    result,
    tags=["baseline", "sma"],
)

# 5. Run validation
validation = workspace.run_validation(
    experiment.experiment_id,
    evidence.evidence_id,
    ValidationType.WALK_FORWARD,
    requested_by="researcher@quantlab.io",
)

# 6. Generate a final report
report = workspace.generate_report(
    hypothesis_id=hypothesis.id,
    experiment_id=experiment.experiment_id,
    evidence_id=evidence.evidence_id,
    validation_id=validation.validation_id,
    conclusions=["Hypothesis supported."],
    recommendations=["Extend to 10-year window."],
    output_path="research/reports/sma_crossover.md",
)

print(report.to_markdown())
```

---

## API Reference

### `ResearchWorkspace`

```python
ResearchWorkspace(
    evidence_root: str,
    *,
    dispatcher: EventDispatcher | None = None,
    verify_checksums: bool = True,
)
```

| Method | Description |
|--------|-------------|
| `create_hypothesis(title, description, author, ...)` | Creates and registers a `Hypothesis` |
| `create_experiment(hypothesis_id, name, ...)` | Creates and registers an `Experiment` |
| `execute_experiment(experiment_id, fn, ...)` | Runs the experiment via `ExperimentRunner` |
| `store_evidence(experiment_id, result, ...)` | Persists `Evidence` to `EvidenceStore` |
| `run_validation(experiment_id, evidence_id, type, ...)` | Creates and runs a `Validation` |
| `generate_report(hypothesis_id, experiment_id, ...)` | Assembles and optionally writes a `ResearchReport` |
| `get_hypothesis(hypothesis_id)` | Returns a registered hypothesis |
| `list_hypotheses()` | Returns all registered hypotheses |
| `get_experiment_result(experiment_id)` | Returns the cached execution result |
| `get_validation(validation_id)` | Returns a validation from the registry |

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `dispatcher` | `EventDispatcher` | Shared kernel dispatcher |
| `experiment_registry` | `ExperimentRegistry` | Underlying experiment registry |
| `validation_registry` | `ValidationRegistry` | Underlying validation registry |
| `evidence_store` | `EvidenceStore` | Underlying evidence store |

---

## Research Report

`ResearchReport.to_markdown()` produces a structured Markdown document with:

- **Hypothesis** – title, author, description, assumptions, outcomes, criteria
- **Experiment Metadata** – ID, dataset/config versions, git commit, parameters, metrics, errors
- **Evidence Summary** – ID, metrics, tags, notes, version
- **Validation Summary** – type, status, confidence score, metrics, warnings, recommendations
- **Conclusions** – researcher-authored conclusion statements
- **Warnings** – non-fatal issues collected across the research cycle
- **Recommendations** – actionable follow-up items

---

## Project Structure

```
packages/research-workspace/
├── src/
│   └── quantlab_research/
│       ├── __init__.py          # Public API surface
│       ├── workspace.py         # ResearchWorkspace orchestrator
│       ├── report.py            # ResearchReport + Markdown renderer
│       ├── exceptions.py        # Exception hierarchy
│       └── version.py           # Package version
├── tests/
│   ├── conftest.py              # Shared fixtures
│   ├── test_workspace.py        # ResearchWorkspace unit & integration tests
│   ├── test_report.py           # ResearchReport / renderer tests
│   ├── test_exceptions.py       # Exception hierarchy tests
│   ├── test_public_api.py       # Public __init__ smoke tests
│   ├── test_version.py          # Version module tests
│   └── test_coverage_supplement.py  # Edge-case branch coverage
├── examples/
│   └── run_research_demo.py     # End-to-end demo script
├── research/                    # Workspace artefact directories
│   ├── hypotheses/
│   ├── experiments/
│   ├── reports/
│   └── evidence/
├── run_research_demo.py         # Convenience top-level entry point
├── pyproject.toml
└── README.md
```

---

## Running Tests

```bash
cd packages/research-workspace
pip install -e ".[dev]" \
    -e ../kernel \
    -e ../experiment-engine \
    -e ../evidence-store \
    -e ../validation-engine

pytest
```

Coverage threshold: **≥ 95 %** (enforced by `pytest-cov`).

---

## Running the Demo

```bash
cd packages/research-workspace
python run_research_demo.py

# Or specify an output directory:
python run_research_demo.py --output-dir /tmp/my-research
```

---

## Events Published

The workspace publishes the following events via the kernel `EventDispatcher`:

| Event Type | Trigger |
|------------|---------|
| `research.hypothesis.created` | `create_hypothesis()` |
| `research.experiment.created` | `create_experiment()` |
| `research.experiment.executed` | `execute_experiment()` |
| `research.evidence.stored` | `store_evidence()` |
| `research.validation.completed` | `run_validation()` |
| `research.report.generated` | `generate_report()` |

---

## Exceptions

| Exception | Raised When |
|-----------|-------------|
| `ResearchWorkspaceException` | Base class for all workspace errors |
| `HypothesisNotFoundException` | Hypothesis ID not found in workspace |
| `ExperimentNotExecutedException` | `store_evidence()` called before `execute_experiment()` |
| `ReportGenerationException` | Missing data or I/O error during report generation |
| `WorkspaceConfigurationException` | Invalid workspace configuration |

---

## Design Principles

1. **Orchestration only** – no duplicated domain logic; all rules live in the delegated packages.
2. **Immutability** – all domain objects are frozen Pydantic models; workspace state is additive.
3. **Auditability** – every workflow step publishes a kernel event; all evidence is checksummed and immutable.
4. **Reproducibility** – git commit, dataset version, configuration version, and random seed are captured at every step.
5. **Type safety** – full PEP 526 type annotations; compatible with `mypy --strict`.

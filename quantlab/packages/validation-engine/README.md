# QuantLab Validation Engine

> **M008.1 – Validation Engine Domain Model**
> Package: `quantlab-validation-engine` · Version: `1.0.0`

---

## Table of Contents

1. [Purpose](#purpose)
2. [Architecture](#architecture)
3. [Domain Model](#domain-model)
4. [Validation Lifecycle](#validation-lifecycle)
5. [Quick Start](#quick-start)
6. [API Reference](#api-reference)
7. [Future Extensions](#future-extensions)
8. [Development](#development)

---

## Purpose

The **Validation Engine** provides the domain model for scientific validation within the QuantLab research platform. It defines immutable value objects, status lifecycle, thread-safe registry, and event publication contracts that future statistical implementations will operate against — without requiring any breaking API changes.

**This milestone (M008.1) does NOT implement:**
- Statistical tests or algorithms
- Walk-forward computation logic
- Cross-validation splits
- Bias detection algorithms
- Confidence scoring logic
- Backtesting or optimisation

It defines the **shapes** these features plug into.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                    quantlab_validation (Public API)                   │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐  │
│  │ ValidationRequest│───▶│   Validation    │───▶│ValidationResult │  │
│  │                 │    │  (lifecycle)    │    │   (outcome)     │  │
│  │ • request_id    │    │  • validation_id│    │  • result_id    │  │
│  │ • experiment_id │    │  • status       │    │  • overall_stat.│  │
│  │ • evidence_id   │    │  • created_at   │    │  • confidence   │  │
│  │ • validation_typ│    │  • started_at   │    │  • metrics      │  │
│  │ • requested_by  │    │  • completed_at │    │  • warnings     │  │
│  │ • parameters    │    │  • metadata     │    │  • errors       │  │
│  └─────────────────┘    │  • result       │    │  • artifacts    │  │
│                          └────────┬────────┘    └─────────────────┘  │
│                                   │                                  │
│                    ┌──────────────▼──────────────┐                  │
│                    │     ValidationMetadata       │                  │
│                    │  (reproducibility snapshot)  │                  │
│                    │  • dataset_version           │                  │
│                    │  • feature_versions          │                  │
│                    │  • configuration_version     │                  │
│                    │  • git_commit                │                  │
│                    │  • python_version            │                  │
│                    │  • platform                  │                  │
│                    │  • execution_environment     │                  │
│                    │  • duration                  │                  │
│                    └─────────────────────────────┘                  │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                   ValidationRegistry                          │   │
│  │  Thread-safe · O(1) get/register/delete · O(n) list/search   │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                   ValidationStatus                            │   │
│  │  CREATED → QUEUED → RUNNING → PASSED / FAILED / WARNING      │   │
│  │                           ↘ CANCELLED (from any active)      │   │
│  └──────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────┘
         │                              │
         ▼                              ▼
  kernel.events                  kernel.logging
  (EventDispatcher)              (get_logger)
```

**Dependencies (reused, not duplicated):**

| Dependency | Usage |
|---|---|
| `kernel.logging` | Structured logging for lifecycle transitions |
| `kernel.events` | `EventDispatcher` / `EventPublisher` for domain events |
| `quantlab-experiment-engine` | `ValidationType` maps to experiment strategies |
| `quantlab-evidence-store` | `evidence_id` links validations to evidence artefacts |

---

## Domain Model

### `ValidationType`

```python
class ValidationType(StrEnum):
    WALK_FORWARD   = "WALK_FORWARD"
    TRAIN_TEST     = "TRAIN_TEST"
    TIME_SERIES    = "TIME_SERIES"
    BIAS_DETECTION = "BIAS_DETECTION"
    CONFIDENCE     = "CONFIDENCE"
    CUSTOM         = "CUSTOM"
```

### `ValidationStatus`

```python
class ValidationStatus(StrEnum):
    CREATED   = "CREATED"    # initial state
    QUEUED    = "QUEUED"     # waiting for executor
    RUNNING   = "RUNNING"    # execution in progress
    PASSED    = "PASSED"     # terminal – successful
    FAILED    = "FAILED"     # terminal – unsuccessful
    WARNING   = "WARNING"    # terminal – passed with issues
    CANCELLED = "CANCELLED"  # terminal – aborted
```

### `ValidationRequest`

Immutable intent record that initiates a validation run.

| Field | Type | Description |
|---|---|---|
| `request_id` | `str` | UUID v4 auto-generated |
| `experiment_id` | `str` | Target experiment |
| `evidence_id` | `str` | Evidence artefact to validate |
| `validation_type` | `ValidationType` | Strategy to apply |
| `requested_by` | `str` | User / service identifier |
| `requested_at` | `datetime` | UTC request timestamp |
| `parameters` | `dict[str, Any]` | Strategy-specific params |
| `notes` | `str` | Optional rationale |

### `Validation`

Central lifecycle entity. Immutable; transitions produce new instances.

| Field | Type | Description |
|---|---|---|
| `validation_id` | `str` | UUID v4 auto-generated |
| `request_id` | `str` | Originating request |
| `experiment_id` | `str` | Target experiment |
| `evidence_id` | `str` | Target evidence |
| `validation_type` | `ValidationType` | Strategy |
| `validator_version` | `str` | Validator semver |
| `created_at` | `datetime` | UTC creation timestamp |
| `started_at` | `datetime \| None` | UTC start timestamp |
| `completed_at` | `datetime \| None` | UTC completion timestamp |
| `status` | `ValidationStatus` | Current lifecycle state |
| `metadata` | `ValidationMetadata \| None` | Reproducibility context |
| `result` | `ValidationResult \| None` | Outcome (set on completion) |

### `ValidationResult`

Terminal outcome record, immutable.

| Field | Type | Description |
|---|---|---|
| `result_id` | `str` | UUID v4 auto-generated |
| `validation_id` | `str` | Parent validation |
| `overall_status` | `ValidationStatus` | Terminal status |
| `confidence_score` | `float \| None` | [0.0, 1.0] |
| `warnings` | `tuple[str, ...]` | Warning messages |
| `errors` | `tuple[str, ...]` | Error messages |
| `metrics` | `dict[str, Any]` | Computed metrics |
| `recommendations` | `tuple[str, ...]` | Researcher guidance |
| `artifacts` | `dict[str, str]` | Label → URI |
| `summary` | `str` | Narrative outcome |

### `ValidationMetadata`

Reproducibility snapshot, immutable.

| Field | Type | Description |
|---|---|---|
| `dataset_version` | `str` | Pinned dataset version |
| `feature_versions` | `dict[str, str]` | Feature → version |
| `configuration_version` | `str` | Config snapshot version |
| `git_commit` | `str` | Git SHA at validation time |
| `python_version` | `str` | Runtime Python version |
| `platform` | `str` | OS platform |
| `execution_environment` | `str` | `local` / `ci` / `cloud` |
| `duration` | `timedelta \| None` | Wall-clock run duration |

---

## Validation Lifecycle

```
CREATED
   │
   ├──► QUEUED ──► RUNNING ──► PASSED    (terminal, successful)
   │         │          │
   │         │          ├──► FAILED      (terminal, unsuccessful)
   │         │          │
   │         │          ├──► WARNING     (terminal, passed with issues)
   │         │          │
   │         │          └──► CANCELLED   (terminal, aborted)
   │         │
   │         └──────────────► CANCELLED
   │
   └────────────────────────► CANCELLED
```

Events published at each transition:

| Transition | Event Type |
|---|---|
| Created | `validation.created` |
| QUEUED → RUNNING | `validation.started` |
| → PASSED / FAILED / WARNING | `validation.completed` |
| → CANCELLED or FAILED | `validation.failed` |

---

## Quick Start

```python
from quantlab_validation import (
    Validation,
    ValidationMetadata,
    ValidationRegistry,
    ValidationRequest,
    ValidationResult,
    ValidationStatus,
    ValidationType,
    validate_status_transition,
)
from datetime import timedelta

# 1. Create a request
request = ValidationRequest(
    experiment_id="exp-001",
    evidence_id="evi-001",
    validation_type=ValidationType.WALK_FORWARD,
    requested_by="researcher@quantlab.io",
    parameters={"window": 252, "step": 21},
    notes="Q4 2024 walk-forward validation run.",
)

# 2. Create the validation entity
validation = Validation(
    request_id=request.request_id,
    experiment_id=request.experiment_id,
    evidence_id=request.evidence_id,
    validation_type=request.validation_type,
)

# 3. Register it
registry = ValidationRegistry()
registered = registry.register(validation)

# 4. Lifecycle transitions (all immutable)
validate_status_transition(registered.status, ValidationStatus.QUEUED, registered.validation_id)
queued = registered.with_status(ValidationStatus.QUEUED)
registry.update(queued)

running = queued.with_started()
registry.update(running)

# 5. Attach metadata
meta = ValidationMetadata.capture(
    dataset_version="v2.1",
    configuration_version="cfg-1.0",
    git_commit="abc1234",
    execution_environment="ci",
    duration=timedelta(minutes=47),
)
running_with_meta = running.with_metadata(meta)

# 6. Complete with result
result = ValidationResult(
    validation_id=validation.validation_id,
    overall_status=ValidationStatus.PASSED,
    confidence_score=0.94,
    metrics={"sharpe_ratio": 1.42, "max_drawdown": -0.08},
    warnings=("Minor data gap at 2023-06-15.",),
    recommendations=("Investigate the June gap before production.",),
    artifacts={"html_report": "/reports/val-001.html"},
    summary="Walk-forward validation passed with high confidence.",
)
completed = running_with_meta.with_completed(result)
registry.update(completed)

print(completed)
# Validation(validation_id='...', validation_type='WALK_FORWARD', status='PASSED')
```

---

## API Reference

### Registry

```python
registry = ValidationRegistry(max_size=None)

registry.register(validation)          # O(1) – raises on duplicate
registry.get(validation_id)            # O(1) – raises if not found
registry.exists(validation_id)         # O(1) – bool
registry.update(validation)            # O(1) – replace entry
registry.delete(validation_id)         # O(1) – raises if not found
registry.list()                        # O(n) – all validations
registry.list(filter_fn=predicate)     # O(n) – filtered snapshot
registry.search(status=...)            # O(n) – field-value search
registry.list_by_status(status)        # O(n) – status filter
registry.list_by_experiment(exp_id)    # O(n) – experiment filter
len(registry)                          # O(1)
validation_id in registry              # O(1)
```

### Status helpers

```python
from quantlab_validation import validate_status_transition, allowed_transitions

validate_status_transition(current, target, validation_id)  # raises on invalid
transitions = allowed_transitions(ValidationStatus.RUNNING)  # frozenset
```

### Serialisation

Every domain model provides `.to_dict()` returning a plain `dict` with ISO timestamp strings:

```python
d = validation.to_dict()   # dict
d = result.to_dict()       # dict
d = meta.to_dict()         # dict (duration as float seconds)
```

---

## Future Extensions

The domain model is designed to accommodate the following without breaking changes:

| Future Feature | Extension Point |
|---|---|
| Walk-forward validator | `ValidationType.WALK_FORWARD` + `parameters` |
| Time-series validator | `ValidationType.TIME_SERIES` + `parameters` |
| Cross-validation | `ValidationType.TRAIN_TEST` + `parameters` |
| Bias detection | `ValidationType.BIAS_DETECTION` + `metrics` |
| Confidence scoring | `ValidationResult.confidence_score` |
| Statistical tests | `ValidationResult.metrics` |
| Distributed execution | `ValidationMetadata.execution_environment` |
| Artifact storage | `ValidationResult.artifacts` |
| Audit trail | `validation.created` / `validation.completed` events |

---

## Development

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install with dev dependencies
pip install -e ".[dev]"

# Run tests with coverage
pytest

# Lint
ruff check src/ tests/

# Format
ruff format src/ tests/
```

### Test Coverage Target: ≥ 95%

The test suite covers:
- Model construction and field validation
- Immutability (frozen Pydantic models)
- Status lifecycle transitions (valid and invalid)
- Registry CRUD and thread safety
- Serialisation (`.to_dict()`)
- Public API (`__all__` completeness)
- All `ValidationType` values through lifecycle

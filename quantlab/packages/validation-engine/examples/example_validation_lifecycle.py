"""
example_validation_lifecycle.py
=================================
End-to-end example of the Validation Engine domain model.

Demonstrates:
- Creating a ValidationRequest
- Creating a Validation entity
- Registering it in the ValidationRegistry
- Driving the full lifecycle: CREATED → QUEUED → RUNNING → PASSED
- Attaching ValidationMetadata (reproducibility snapshot)
- Completing with a ValidationResult
- Querying and searching the registry
- Serialisation to dict

Run:
    python examples/example_validation_lifecycle.py
"""

from __future__ import annotations

from datetime import timedelta

from quantlab_validation import (
    Validation,
    ValidationMetadata,
    ValidationRegistry,
    ValidationRequest,
    ValidationResult,
    ValidationStatus,
    ValidationType,
    allowed_transitions,
    validate_status_transition,
)

SEPARATOR = "─" * 60


def section(title: str) -> None:
    print(f"\n{SEPARATOR}")
    print(f"  {title}")
    print(SEPARATOR)


def main() -> None:
    # ------------------------------------------------------------------
    # 1. Create a ValidationRequest
    # ------------------------------------------------------------------
    section("1. Create a ValidationRequest")

    request = ValidationRequest(
        experiment_id="exp-sma-crossover-v3",
        evidence_id="evi-sma-crossover-v3-results",
        validation_type=ValidationType.WALK_FORWARD,
        requested_by="researcher@quantlab.io",
        parameters={
            "window": 252,
            "step": 21,
            "min_train_periods": 504,
        },
        notes="Q4 2024 walk-forward validation for SMA crossover strategy.",
    )

    print(f"Request ID      : {request.request_id}")
    print(f"Experiment ID   : {request.experiment_id}")
    print(f"Evidence ID     : {request.evidence_id}")
    print(f"Validation Type : {request.validation_type}")
    print(f"Requested By    : {request.requested_by}")
    print(f"Parameters      : {request.parameters}")

    # ------------------------------------------------------------------
    # 2. Create a Validation entity
    # ------------------------------------------------------------------
    section("2. Create a Validation entity")

    validation = Validation(
        request_id=request.request_id,
        experiment_id=request.experiment_id,
        evidence_id=request.evidence_id,
        validation_type=request.validation_type,
    )

    print(f"Validation ID   : {validation.validation_id}")
    print(f"Status          : {validation.status}")
    print(f"Is Complete     : {validation.is_complete}")
    print(f"repr            : {validation!r}")

    # ------------------------------------------------------------------
    # 3. Register in the registry
    # ------------------------------------------------------------------
    section("3. Register in ValidationRegistry")

    registry = ValidationRegistry()
    registered = registry.register(validation)

    print(f"Registry size   : {len(registry)}")
    print(f"Exists check    : {registry.exists(registered.validation_id)}")
    print(f"Registry repr   : {registry!r}")

    # ------------------------------------------------------------------
    # 4. Lifecycle: CREATED → QUEUED
    # ------------------------------------------------------------------
    section("4. Transition: CREATED → QUEUED")

    allowed = allowed_transitions(registered.status)
    print(f"Allowed from CREATED : {[s.value for s in allowed]}")

    validate_status_transition(registered.status, ValidationStatus.QUEUED, registered.validation_id)
    queued = registered.with_status(ValidationStatus.QUEUED)
    registry.update(queued)

    print(f"New status      : {registry.get(registered.validation_id).status}")

    # ------------------------------------------------------------------
    # 5. Lifecycle: QUEUED → RUNNING
    # ------------------------------------------------------------------
    section("5. Transition: QUEUED → RUNNING")

    validate_status_transition(queued.status, ValidationStatus.RUNNING, queued.validation_id)
    running = queued.with_started()
    registry.update(running)

    current = registry.get(registered.validation_id)
    print(f"New status      : {current.status}")
    print(f"Started at      : {current.started_at}")
    print(f"Is Running      : {current.is_running}")

    # ------------------------------------------------------------------
    # 6. Attach ValidationMetadata
    # ------------------------------------------------------------------
    section("6. Attach ValidationMetadata (reproducibility snapshot)")

    meta = ValidationMetadata.capture(
        dataset_version="v2.1",
        configuration_version="cfg-1.0",
        git_commit="a1b2c3d4e5f6",
        feature_versions={"sma_20": "v1.0", "sma_50": "v1.0"},
        execution_environment="ci",
    )
    running_with_meta = running.with_metadata(meta)
    registry.update(running_with_meta)

    print(f"Dataset version : {meta.dataset_version}")
    print(f"Git commit      : {meta.git_commit}")
    print(f"Python version  : {meta.python_version[:20]}...")
    print(f"Platform        : {meta.platform}")
    print(f"Environment     : {meta.execution_environment}")

    # ------------------------------------------------------------------
    # 7. Complete with a ValidationResult (PASSED)
    # ------------------------------------------------------------------
    section("7. Complete: RUNNING → PASSED")

    meta_with_duration = meta.with_duration(timedelta(minutes=47, seconds=13))

    result = ValidationResult(
        validation_id=validation.validation_id,
        overall_status=ValidationStatus.PASSED,
        confidence_score=0.94,
        metrics={
            "sharpe_ratio": 1.42,
            "max_drawdown": -0.082,
            "win_rate": 0.613,
            "cagr": 0.187,
            "num_folds": 12,
        },
        warnings=("Minor data gap detected at 2023-06-15 (2 trading days).",),
        errors=(),
        recommendations=(
            "Investigate the June 2023 data gap before production deployment.",
            "Consider extending training window to 756 days.",
        ),
        artifacts={
            "html_report": "/reports/walk-forward/val-001.html",
            "fold_chart": "/reports/walk-forward/val-001-folds.png",
        },
        summary=(
            "Walk-forward validation passed with high confidence (0.94). "
            "12 folds completed. Sharpe ratio: 1.42. "
            "One minor data gap flagged for review."
        ),
    )

    completed = running_with_meta.with_metadata(meta_with_duration).with_completed(result)
    registry.update(completed)

    final = registry.get(validation.validation_id)
    print(f"Final status    : {final.status}")
    print(f"Passed          : {final.passed}")
    print(f"Is Complete     : {final.is_complete}")
    print(f"Confidence      : {final.result.confidence_score}")  # type: ignore[union-attr]
    print(f"Sharpe ratio    : {final.result.metrics.get('sharpe_ratio')}")  # type: ignore[union-attr]
    print(f"Completed at    : {final.completed_at}")
    print(f"Duration        : {final.metadata.duration}")  # type: ignore[union-attr]

    # ------------------------------------------------------------------
    # 8. Registry queries
    # ------------------------------------------------------------------
    section("8. Registry queries")

    # Add a second validation for query demonstration
    req2 = ValidationRequest(
        experiment_id="exp-rsi-v1",
        evidence_id="evi-rsi-v1",
        validation_type=ValidationType.BIAS_DETECTION,
        requested_by="researcher@quantlab.io",
    )
    v2 = Validation(
        request_id=req2.request_id,
        experiment_id=req2.experiment_id,
        evidence_id=req2.evidence_id,
        validation_type=req2.validation_type,
    )
    registry.register(v2)

    print(f"\nTotal validations   : {len(registry)}")

    by_exp = registry.list_by_experiment("exp-sma-crossover-v3")
    print(f"By experiment_id    : {len(by_exp)} found")

    by_status = registry.list_by_status(ValidationStatus.CREATED)
    print(f"By status CREATED   : {len(by_status)} found")

    by_status_passed = registry.list_by_status(ValidationStatus.PASSED)
    print(f"By status PASSED    : {len(by_status_passed)} found")

    search_result = registry.search(validation_type=ValidationType.WALK_FORWARD)
    print(f"Search WALK_FORWARD : {len(search_result)} found")

    # ------------------------------------------------------------------
    # 9. Serialisation
    # ------------------------------------------------------------------
    section("9. Serialisation (.to_dict())")

    d = completed.to_dict()
    print(f"Keys              : {sorted(d.keys())}")
    print(f"status            : {d['status']}")
    print(f"validation_type   : {d['validation_type']}")
    print(f"created_at (ISO)  : {d['created_at']}")
    result_d = d.get("result", {})
    if isinstance(result_d, dict):
        print(f"result.status     : {result_d.get('overall_status')}")
        print(f"result.confidence : {result_d.get('confidence_score')}")

    meta_d = d.get("metadata", {})
    if isinstance(meta_d, dict):
        print(f"metadata.duration : {meta_d.get('duration')}s")

    section("✓ All lifecycle steps completed successfully")
    print()


if __name__ == "__main__":
    main()

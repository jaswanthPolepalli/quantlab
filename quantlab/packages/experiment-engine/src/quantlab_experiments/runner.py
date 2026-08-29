"""
quantlab_experiments.runner
============================
Experiment Runner – orchestrates the full experiment lifecycle.

The Runner owns status transitions, event publication, artifact capture,
and result assembly.  It is deliberately synchronous so that the current
implementation is simple and correct.  The public API is designed so that
an async runner can be introduced later without breaking callers.

Lifecycle
---------
1. validate()   – pre-flight checks
2. run()        – transition → QUEUED → RUNNING → COMPLETED / FAILED
3. cancel()     – transition → CANCELLED (if not terminal)
4. resume()     – re-register and re-run a previously cancelled experiment

Events published
----------------
- experiment.started
- experiment.completed
- experiment.failed
- experiment.cancelled
"""

from __future__ import annotations

import time
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from kernel.events import Event, EventDispatcher
from kernel.logging import get_logger

from quantlab_experiments.artifacts import ExperimentArtifact
from quantlab_experiments.exceptions import (
    ExperimentAlreadyRunningException,
    ExperimentNotFoundException,
    InvalidExperimentException,
    RunnerException,
)
from quantlab_experiments.experiment import Experiment
from quantlab_experiments.registry import ExperimentRegistry
from quantlab_experiments.result import ExperimentResult
from quantlab_experiments.status import ExperimentStatus, validate_transition

# ---------------------------------------------------------------------------
# Types
# ---------------------------------------------------------------------------

ExperimentCallable = Callable[[Experiment], dict[str, Any]]
"""
Signature for the user-supplied experiment function.

Receives the :class:`~quantlab_experiments.experiment.Experiment` and must
return a dict of ``{metric_name: float}``.  The runner handles all
lifecycle transitions; the callable should not mutate registry state.
"""

_LOGGER = get_logger("quantlab.experiments.runner")

# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------


class ExperimentRunner:
    """Synchronous experiment runner.

    Parameters
    ----------
    registry:
        The :class:`~quantlab_experiments.registry.ExperimentRegistry`
        where experiments are stored.
    dispatcher:
        The :class:`~kernel.events.EventDispatcher` used to publish
        lifecycle events.
    """

    def __init__(
        self,
        registry: ExperimentRegistry,
        dispatcher: EventDispatcher,
    ) -> None:
        self._registry = registry
        self._dispatcher = dispatcher

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def validate(self, experiment: Experiment) -> None:
        """Validate an experiment before running.

        Checks that all required fields are non-empty and that the
        experiment is in a runnable state.

        Raises
        ------
        InvalidExperimentException
            If validation fails.
        """
        errors: list[str] = []

        if not experiment.hypothesis_id.strip():
            errors.append("hypothesis_id must not be blank.")
        if not experiment.dataset_version.strip():
            errors.append("dataset_version must not be blank.")
        if not experiment.git_commit.strip():
            errors.append("git_commit must not be blank.")
        if not experiment.configuration_version.strip():
            errors.append("configuration_version must not be blank.")

        if experiment.status.is_terminal:
            errors.append(
                f"Experiment is in terminal status {experiment.status.value!r} "
                "and cannot be run."
            )
        if experiment.status == ExperimentStatus.RUNNING:
            errors.append(
                "Experiment is already RUNNING. "
                "Cancel or wait for the current run to finish."
            )

        if errors:
            raise InvalidExperimentException(
                "; ".join(errors),
                experiment_id=experiment.experiment_id,
            )

    def run(
        self,
        experiment_id: str,
        experiment_fn: ExperimentCallable,
        *,
        notes: list[str] | None = None,
    ) -> ExperimentResult:
        """Execute the experiment identified by *experiment_id*.

        The runner:
        1. Loads the experiment from the registry.
        2. Validates it.
        3. Transitions status to QUEUED then RUNNING.
        4. Invokes *experiment_fn*.
        5. Transitions status to COMPLETED or FAILED.
        6. Assembles and returns the :class:`~quantlab_experiments.result.ExperimentResult`.

        Parameters
        ----------
        experiment_id:
            ID of the registered experiment to run.
        experiment_fn:
            Callable that performs the actual experiment logic.  Must
            return a ``dict[str, float]`` of metrics.
        notes:
            Optional researcher notes to attach to the result.

        Returns
        -------
        ExperimentResult
            The complete result of the experiment run.

        Raises
        ------
        ExperimentNotFoundException
            If the experiment is not in the registry.
        InvalidExperimentException
            If pre-flight validation fails.
        ExperimentAlreadyRunningException
            If the experiment is already in RUNNING state.
        """
        experiment = self._registry.get(experiment_id)

        if experiment.status == ExperimentStatus.RUNNING:
            raise ExperimentAlreadyRunningException(experiment_id)

        self.validate(experiment)

        # ── QUEUED ──────────────────────────────────────────────────────
        experiment = self._transition(experiment, ExperimentStatus.QUEUED)
        _LOGGER.info(
            "Experiment queued: %s (%s)", experiment.experiment_id, experiment.name
        )

        # ── RUNNING ─────────────────────────────────────────────────────
        experiment = self._transition(experiment, ExperimentStatus.RUNNING)
        start_time = datetime.now(tz=UTC)
        artifact_start = ExperimentArtifact.from_experiment(
            experiment, execution_timestamp=start_time
        )

        _LOGGER.info(
            "Experiment started: %s (%s)", experiment.experiment_id, experiment.name
        )
        self._publish(
            "experiment.started",
            experiment,
            payload={"started_at": start_time.isoformat()},
        )

        result = ExperimentResult(
            experiment_id=experiment.experiment_id,
            status=ExperimentStatus.RUNNING,
            start_time=start_time,
            notes=tuple(notes or []),
        )

        # ── Execute ─────────────────────────────────────────────────────
        start_ns = time.perf_counter_ns()
        run_errors: list[str] = []
        run_warnings: list[str] = []
        metrics: dict[str, float] = {}

        try:
            metrics = experiment_fn(experiment)
            if not isinstance(metrics, dict):
                raise RunnerException(
                    f"experiment_fn must return dict[str, float]; got {type(metrics).__name__}",
                    experiment_id=experiment_id,
                )
        except (RunnerException, InvalidExperimentException):
            raise
        except Exception as exc:  # noqa: BLE001
            run_errors.append(f"{type(exc).__name__}: {exc}")

        duration_seconds = (time.perf_counter_ns() - start_ns) / 1e9
        end_time = datetime.now(tz=UTC)

        artifact = artifact_start.with_duration(duration_seconds)

        # ── COMPLETED / FAILED ──────────────────────────────────────────
        if run_errors:
            final_status = ExperimentStatus.FAILED
            experiment = self._transition(experiment, ExperimentStatus.FAILED)
            _LOGGER.error(
                "Experiment failed: %s — %s",
                experiment.experiment_id,
                run_errors[0],
            )
            self._publish(
                "experiment.failed",
                experiment,
                payload={"errors": run_errors, "duration": duration_seconds},
            )
        else:
            final_status = ExperimentStatus.COMPLETED
            experiment = self._transition(experiment, ExperimentStatus.COMPLETED)
            _LOGGER.info(
                "Experiment completed: %s (%.3fs)", experiment.experiment_id, duration_seconds
            )
            self._publish(
                "experiment.completed",
                experiment,
                payload={"metrics": metrics, "duration": duration_seconds},
            )

        result = result.with_completion(
            status=final_status,
            end_time=end_time,
            metrics=metrics,
            notes=[],  # notes already captured in initial result
            warnings=run_warnings,
            errors=run_errors,
            artifact=artifact,
        )
        return result

    def cancel(self, experiment_id: str, *, reason: str = "Cancelled by user.") -> Experiment:
        """Cancel the experiment identified by *experiment_id*.

        Valid from REGISTERED, QUEUED, or RUNNING state.

        Parameters
        ----------
        experiment_id:
            ID of the experiment to cancel.
        reason:
            Human-readable reason for cancellation (logged and published).

        Returns
        -------
        Experiment
            The experiment in CANCELLED state.

        Raises
        ------
        ExperimentNotFoundException
            If not in the registry.
        InvalidStatusTransitionException
            If the experiment is already in a terminal state.
        """
        experiment = self._registry.get(experiment_id)
        experiment = self._transition(experiment, ExperimentStatus.CANCELLED)
        _LOGGER.info(
            "Experiment cancelled: %s — %s", experiment.experiment_id, reason
        )
        self._publish(
            "experiment.cancelled",
            experiment,
            payload={"reason": reason},
        )
        return experiment

    def resume(
        self,
        cancelled_experiment: Experiment,
        experiment_fn: ExperimentCallable,
        *,
        notes: list[str] | None = None,
    ) -> ExperimentResult:
        """Re-register and re-run a CANCELLED experiment.

        A new experiment is created from *cancelled_experiment* (preserving
        all parameters) and immediately registered and run.

        Parameters
        ----------
        cancelled_experiment:
            The previously cancelled experiment to resume.
        experiment_fn:
            The experiment callable to invoke.
        notes:
            Additional notes to attach to the new run.

        Returns
        -------
        ExperimentResult
            Result of the resumed execution.
        """
        if cancelled_experiment.status != ExperimentStatus.CANCELLED:
            raise InvalidExperimentException(
                f"Only CANCELLED experiments can be resumed; "
                f"current status is {cancelled_experiment.status.value!r}.",
                experiment_id=cancelled_experiment.experiment_id,
            )

        # Build a fresh experiment (new ID) cloned from the cancelled one.
        resumed = Experiment(
            hypothesis_id=cancelled_experiment.hypothesis_id,
            name=cancelled_experiment.name,
            description=cancelled_experiment.description,
            dataset_version=cancelled_experiment.dataset_version,
            feature_versions=dict(cancelled_experiment.feature_versions),
            configuration_version=cancelled_experiment.configuration_version,
            git_commit=cancelled_experiment.git_commit,
            parameters=dict(cancelled_experiment.parameters),
            random_seed=cancelled_experiment.random_seed,
        )
        _LOGGER.info(
            "Resuming experiment: %s as new experiment %s",
            cancelled_experiment.experiment_id,
            resumed.experiment_id,
        )
        self._registry.register(resumed)
        return self.run(resumed.experiment_id, experiment_fn, notes=notes)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _transition(
        self, experiment: Experiment, target: ExperimentStatus
    ) -> Experiment:
        """Validate, apply, and persist a status transition."""
        validate_transition(experiment.status, target, experiment.experiment_id)
        updated = experiment.with_status(target)
        self._registry.update(updated)
        _LOGGER.debug(
            "Status transition: %s → %s (%s)",
            experiment.status.value,
            target.value,
            experiment.experiment_id,
        )
        return updated

    def _publish(
        self,
        event_type: str,
        experiment: Experiment,
        *,
        payload: Any = None,
    ) -> Event:
        """Publish a lifecycle event via the kernel dispatcher."""
        event = Event(
            event_type=event_type,
            source="quantlab.experiments.runner",
            payload=payload,
            metadata={
                "experiment_id": experiment.experiment_id,
                "experiment_name": experiment.name,
                "status": experiment.status.value,
            },
        )
        return self._dispatcher.publish(event)

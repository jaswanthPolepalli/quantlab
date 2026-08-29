"""
quantlab_research.workspace
============================
ResearchWorkspace – the central orchestrator.

The workspace wires together the four downstream packages:

- **kernel**              → event dispatcher, logging
- **experiment-engine**   → Hypothesis, Experiment, ExperimentRunner,
                            ExperimentRegistry
- **evidence-store**      → EvidenceStore, Evidence
- **validation-engine**   → ValidationRequest, Validation,
                            ValidationRegistry, ValidationResult

It does NOT duplicate any logic owned by those packages.  Every method is
a thin orchestration layer that:

1. Delegates construction/execution to the appropriate package.
2. Stores the result in the correct registry/store.
3. Publishes a lifecycle event via the kernel dispatcher.
4. Returns a typed value object.

Workflow
--------
::

    workspace = ResearchWorkspace(evidence_root="/tmp/evidence")

    hypothesis  = workspace.create_hypothesis(title=..., ...)
    experiment  = workspace.create_experiment(hypothesis_id=..., ...)
    result      = workspace.execute_experiment(experiment.experiment_id, fn)
    evidence    = workspace.store_evidence(experiment.experiment_id, result)
    validation  = workspace.run_validation(experiment.experiment_id,
                                           evidence.evidence_id, ...)
    report      = workspace.generate_report(
                      hypothesis_id=hypothesis.id,
                      experiment_id=experiment.experiment_id,
                      evidence_id=evidence.evidence_id,
                      validation_id=validation.validation_id,
                  )
"""

from __future__ import annotations

import os
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from kernel.events import EventDispatcher
from kernel.logging import get_logger

from quantlab_evidence.evidence import Evidence
from quantlab_evidence.store import EvidenceStore

from quantlab_experiments.experiment import Experiment
from quantlab_experiments.hypothesis import Hypothesis
from quantlab_experiments.registry import ExperimentRegistry
from quantlab_experiments.result import ExperimentResult
from quantlab_experiments.runner import ExperimentRunner

from quantlab_validation.validation import Validation
from quantlab_validation.validation_registry import ValidationRegistry
from quantlab_validation.validation_request import ValidationRequest, ValidationType
from quantlab_validation.validation_result import ValidationResult
from quantlab_validation.validation_status import ValidationStatus, validate_status_transition

from quantlab_research.exceptions import (
    ExperimentNotExecutedException,
    HypothesisNotFoundException,
    ReportGenerationException,
)
from quantlab_research.report import (
    EvidenceSummaryRecord,
    ResearchReport,
    ValidationSummaryRecord,
)

_LOG = get_logger("quantlab.research.workspace")

# Type alias for experiment callables (mirrors ExperimentRunner)
ExperimentCallable = Callable[[Experiment], dict[str, Any]]


class ResearchWorkspace:
    """Orchestrates the complete QuantLab research workflow.

    Parameters
    ----------
    evidence_root:
        Filesystem directory where evidence will be persisted by the
        :class:`~quantlab_evidence.store.EvidenceStore`.
    dispatcher:
        Shared kernel :class:`~kernel.events.EventDispatcher`.
        A new one is created automatically if not supplied.
    verify_checksums:
        Passed directly to :class:`~quantlab_evidence.store.EvidenceStore`.
        Default ``True``.
    """

    def __init__(
        self,
        evidence_root: str,
        *,
        dispatcher: EventDispatcher | None = None,
        verify_checksums: bool = True,
    ) -> None:
        self._dispatcher = dispatcher or EventDispatcher()
        self._exp_registry = ExperimentRegistry()
        self._val_registry = ValidationRegistry()
        self._evidence_store = EvidenceStore(
            evidence_root,
            dispatcher=self._dispatcher,
            verify_checksums=verify_checksums,
        )
        self._runner = ExperimentRunner(self._exp_registry, self._dispatcher)

        # In-memory maps for fast lookup by ID
        self._hypotheses: dict[str, Hypothesis] = {}
        self._results: dict[str, ExperimentResult] = {}  # keyed by experiment_id
        self._validations: dict[str, Validation] = {}    # keyed by validation_id

        _LOG.info(
            "ResearchWorkspace initialised",
            extra={"evidence_root": os.path.abspath(evidence_root)},
        )

    # ------------------------------------------------------------------
    # 1. create_hypothesis
    # ------------------------------------------------------------------

    def create_hypothesis(
        self,
        title: str,
        description: str,
        author: str,
        *,
        tags: list[str] | None = None,
        assumptions: list[str] | None = None,
        expected_outcomes: list[str] | None = None,
        success_criteria: list[str] | None = None,
    ) -> Hypothesis:
        """Create and register a new :class:`~quantlab_experiments.hypothesis.Hypothesis`.

        Parameters
        ----------
        title:
            Short, human-readable title (max 200 characters).
        description:
            Full narrative description of the hypothesis.
        author:
            Researcher identifier.
        tags:
            Categorical labels for filtering.
        assumptions:
            Explicit assumptions the hypothesis relies upon.
        expected_outcomes:
            Predicted observable outcomes.
        success_criteria:
            Measurable thresholds that define a successful test.

        Returns
        -------
        Hypothesis
            The newly created and registered hypothesis.
        """
        hypothesis = Hypothesis(
            title=title,
            description=description,
            author=author,
            tags=tags or [],
            assumptions=assumptions or [],
            expected_outcomes=expected_outcomes or [],
            success_criteria=success_criteria or [],
        )
        self._hypotheses[hypothesis.id] = hypothesis

        self._dispatcher.publish(
            _event(
                "research.hypothesis.created",
                {
                    "hypothesis_id": hypothesis.id,
                    "title": hypothesis.title,
                    "author": hypothesis.author,
                },
            )
        )
        _LOG.info(
            "Hypothesis created: %s (%s)", hypothesis.id, hypothesis.title
        )
        return hypothesis

    # ------------------------------------------------------------------
    # 2. create_experiment
    # ------------------------------------------------------------------

    def create_experiment(
        self,
        hypothesis_id: str,
        name: str,
        description: str,
        dataset_version: str,
        configuration_version: str,
        git_commit: str,
        *,
        parameters: dict[str, Any] | None = None,
        feature_versions: dict[str, str] | None = None,
        random_seed: int = 42,
    ) -> Experiment:
        """Create and register a new :class:`~quantlab_experiments.experiment.Experiment`.

        The hypothesis with *hypothesis_id* must already exist in the workspace.

        Parameters
        ----------
        hypothesis_id:
            ID of the hypothesis this experiment will test.
        name:
            Short experiment name (max 200 characters).
        description:
            Full narrative description of the experiment.
        dataset_version:
            Pinned dataset version string.
        configuration_version:
            Version of the configuration snapshot used.
        git_commit:
            Git commit hash at experiment definition time.
        parameters:
            Arbitrary key/value pairs parameterising the experiment.
        feature_versions:
            Mapping of feature-name → version string.
        random_seed:
            Seed for reproducibility.

        Returns
        -------
        Experiment
            The newly created and registered experiment.

        Raises
        ------
        HypothesisNotFoundException
            If *hypothesis_id* is not registered in this workspace.
        """
        if hypothesis_id not in self._hypotheses:
            raise HypothesisNotFoundException(hypothesis_id)

        experiment = Experiment(
            hypothesis_id=hypothesis_id,
            name=name,
            description=description,
            dataset_version=dataset_version,
            configuration_version=configuration_version,
            git_commit=git_commit,
            parameters=parameters or {},
            feature_versions=feature_versions or {},
            random_seed=random_seed,
        )
        registered = self._exp_registry.register(experiment)

        self._dispatcher.publish(
            _event(
                "research.experiment.created",
                {
                    "experiment_id": registered.experiment_id,
                    "hypothesis_id": hypothesis_id,
                    "name": name,
                },
            )
        )
        _LOG.info(
            "Experiment created: %s (%s)", registered.experiment_id, registered.name
        )
        return registered

    # ------------------------------------------------------------------
    # 3. execute_experiment
    # ------------------------------------------------------------------

    def execute_experiment(
        self,
        experiment_id: str,
        experiment_fn: ExperimentCallable,
        *,
        notes: list[str] | None = None,
    ) -> ExperimentResult:
        """Execute the experiment identified by *experiment_id*.

        Delegates fully to :class:`~quantlab_experiments.runner.ExperimentRunner`.
        The resulting :class:`~quantlab_experiments.result.ExperimentResult` is
        cached internally so that :meth:`store_evidence` can retrieve it.

        Parameters
        ----------
        experiment_id:
            ID of a registered experiment.
        experiment_fn:
            Callable that performs the experiment logic.  Must accept an
            :class:`~quantlab_experiments.experiment.Experiment` and return
            ``dict[str, float]``.
        notes:
            Optional researcher notes attached to the result.

        Returns
        -------
        ExperimentResult
            The complete result of the run.
        """
        result = self._runner.run(experiment_id, experiment_fn, notes=notes)
        self._results[experiment_id] = result

        self._dispatcher.publish(
            _event(
                "research.experiment.executed",
                {
                    "experiment_id": experiment_id,
                    "status": result.status.value,
                    "duration": result.duration,
                },
            )
        )
        _LOG.info(
            "Experiment executed: %s → %s", experiment_id, result.status.value
        )
        return result

    # ------------------------------------------------------------------
    # 4. store_evidence
    # ------------------------------------------------------------------

    def store_evidence(
        self,
        experiment_id: str,
        result: ExperimentResult,
        *,
        notes: str = "",
        tags: list[str] | None = None,
        artifacts: dict[str, str] | None = None,
    ) -> Evidence:
        """Persist evidence derived from an experiment result.

        Constructs an :class:`~quantlab_evidence.evidence.Evidence` record
        from the experiment metadata and the execution result, then saves it
        to the :class:`~quantlab_evidence.store.EvidenceStore`.

        Parameters
        ----------
        experiment_id:
            ID of the experiment whose result is being stored.
        result:
            The execution result (must be from :meth:`execute_experiment`).
        notes:
            Free-form researcher notes.
        tags:
            Searchable labels.
        artifacts:
            Mapping of artifact name → URI/path.

        Returns
        -------
        Evidence
            The persisted evidence record.

        Raises
        ------
        ExperimentNotExecutedException
            If the experiment has no cached result in this workspace.
        """
        if experiment_id not in self._results:
            raise ExperimentNotExecutedException(experiment_id)

        experiment = self._exp_registry.get(experiment_id)
        hypothesis_id = experiment.hypothesis_id

        evidence = Evidence(
            experiment_id=experiment_id,
            hypothesis_id=hypothesis_id,
            dataset_version=experiment.dataset_version,
            feature_versions=dict(experiment.feature_versions),
            configuration_version=experiment.configuration_version,
            git_commit=experiment.git_commit,
            parameters=dict(experiment.parameters),
            metrics=dict(result.metrics),
            artifacts=artifacts or {},
            notes=notes,
            tags=tuple(tags or []),
        )
        saved = self._evidence_store.save(evidence)

        self._dispatcher.publish(
            _event(
                "research.evidence.stored",
                {
                    "evidence_id": saved.evidence_id,
                    "experiment_id": experiment_id,
                    "hypothesis_id": hypothesis_id,
                },
            )
        )
        _LOG.info(
            "Evidence stored: %s for experiment %s", saved.evidence_id, experiment_id
        )
        return saved

    # ------------------------------------------------------------------
    # 5. run_validation
    # ------------------------------------------------------------------

    def run_validation(
        self,
        experiment_id: str,
        evidence_id: str,
        validation_type: ValidationType,
        requested_by: str,
        *,
        parameters: dict[str, Any] | None = None,
        validation_fn: Callable[[Validation], ValidationResult] | None = None,
    ) -> Validation:
        """Create and execute a validation for an experiment's evidence.

        Constructs a :class:`~quantlab_validation.validation_request.ValidationRequest`,
        creates a :class:`~quantlab_validation.validation.Validation`, runs
        the lifecycle transitions (CREATED → QUEUED → RUNNING → terminal),
        and attaches the result.

        Parameters
        ----------
        experiment_id:
            ID of the experiment being validated.
        evidence_id:
            ID of the evidence artefact under validation.
        validation_type:
            Strategy to apply.
        requested_by:
            Identifier of the researcher/service.
        parameters:
            Strategy-specific parameterisation.
        validation_fn:
            Optional callable that receives the running
            :class:`~quantlab_validation.validation.Validation` and returns a
            :class:`~quantlab_validation.validation_result.ValidationResult`.
            If omitted, a default PASSED result is produced.

        Returns
        -------
        Validation
            The completed (terminal) validation entity.
        """
        request = ValidationRequest(
            experiment_id=experiment_id,
            evidence_id=evidence_id,
            validation_type=validation_type,
            requested_by=requested_by,
            parameters=parameters or {},
        )

        validation = Validation(
            request_id=request.request_id,
            experiment_id=experiment_id,
            evidence_id=evidence_id,
            validation_type=validation_type,
        )
        self._val_registry.register(validation)

        # CREATED → QUEUED
        validate_status_transition(
            validation.status, ValidationStatus.QUEUED, validation.validation_id
        )
        validation = validation.with_status(ValidationStatus.QUEUED)
        self._val_registry.update(validation)

        # QUEUED → RUNNING
        validate_status_transition(
            validation.status, ValidationStatus.RUNNING, validation.validation_id
        )
        validation = validation.with_started(datetime.now(tz=UTC))
        self._val_registry.update(validation)

        # Execute the validation callable (or produce a default PASSED result)
        if validation_fn is not None:
            val_result = validation_fn(validation)
        else:
            val_result = ValidationResult(
                validation_id=validation.validation_id,
                overall_status=ValidationStatus.PASSED,
                summary="Default PASSED result produced by ResearchWorkspace.",
            )

        # RUNNING → terminal (PASSED / FAILED / WARNING)
        validation = validation.with_completed(val_result, completed_at=datetime.now(tz=UTC))
        self._val_registry.update(validation)
        self._validations[validation.validation_id] = validation

        self._dispatcher.publish(
            _event(
                "research.validation.completed",
                {
                    "validation_id": validation.validation_id,
                    "experiment_id": experiment_id,
                    "evidence_id": evidence_id,
                    "status": validation.status.value,
                },
            )
        )
        _LOG.info(
            "Validation completed: %s → %s", validation.validation_id, validation.status.value
        )
        return validation

    # ------------------------------------------------------------------
    # 6. generate_report
    # ------------------------------------------------------------------

    def generate_report(
        self,
        hypothesis_id: str,
        experiment_id: str,
        evidence_id: str,
        validation_id: str,
        *,
        conclusions: list[str] | None = None,
        warnings: list[str] | None = None,
        recommendations: list[str] | None = None,
        output_path: str | None = None,
    ) -> ResearchReport:
        """Generate a complete :class:`~quantlab_research.report.ResearchReport`.

        Parameters
        ----------
        hypothesis_id:
            ID of the hypothesis to include.
        experiment_id:
            ID of the experiment to include.
        evidence_id:
            ID of the evidence record to summarise.
        validation_id:
            ID of the validation to summarise.
        conclusions:
            Researcher-authored conclusion statements.
        warnings:
            Non-fatal issues to highlight in the report.
        recommendations:
            Actionable items for follow-up research.
        output_path:
            If provided, the Markdown report is written to this file path.

        Returns
        -------
        ResearchReport
            The structured report object.

        Raises
        ------
        HypothesisNotFoundException
            If *hypothesis_id* is not registered.
        ReportGenerationException
            If required data (experiment result, evidence, validation) is missing.
        """
        # --- gather hypothesis ---
        if hypothesis_id not in self._hypotheses:
            raise HypothesisNotFoundException(hypothesis_id)
        hypothesis = self._hypotheses[hypothesis_id]

        # --- gather experiment ---
        try:
            experiment = self._exp_registry.get(experiment_id)
        except Exception as exc:
            raise ReportGenerationException(
                f"Experiment {experiment_id!r} not found: {exc}"
            ) from exc

        # --- gather experiment result ---
        result = self._results.get(experiment_id)
        if result is None:
            raise ReportGenerationException(
                f"No execution result found for experiment {experiment_id!r}. "
                "Run execute_experiment() first."
            )

        # --- gather evidence ---
        try:
            evidence = self._evidence_store.load(evidence_id)
        except Exception as exc:
            raise ReportGenerationException(
                f"Evidence {evidence_id!r} not found: {exc}"
            ) from exc

        # --- gather validation ---
        validation = self._validations.get(validation_id)
        if validation is None:
            try:
                validation = self._val_registry.get(validation_id)
            except Exception as exc:
                raise ReportGenerationException(
                    f"Validation {validation_id!r} not found: {exc}"
                ) from exc

        # --- build embedded summaries ---
        evidence_summary = EvidenceSummaryRecord(
            evidence_id=evidence.evidence_id,
            experiment_id=evidence.experiment_id,
            hypothesis_id=evidence.hypothesis_id,
            dataset_version=evidence.dataset_version,
            configuration_version=evidence.configuration_version,
            git_commit=evidence.git_commit,
            metrics=dict(evidence.metrics),
            tags=evidence.tags,
            version=evidence.version,
            notes=evidence.notes,
        )

        val_result = validation.result
        validation_summary = ValidationSummaryRecord(
            validation_id=validation.validation_id,
            validation_type=validation.validation_type.value,
            status=validation.status.value,
            confidence_score=val_result.confidence_score if val_result else None,
            warnings=val_result.warnings if val_result else (),
            errors=val_result.errors if val_result else (),
            metrics=val_result.metrics if val_result else {},
            recommendations=val_result.recommendations if val_result else (),
            summary=val_result.summary if val_result else "",
        )

        report = ResearchReport(
            hypothesis=hypothesis,
            experiment=experiment,
            experiment_result=result,
            evidence_summary=evidence_summary,
            validation_summary=validation_summary,
            conclusions=tuple(conclusions or []),
            warnings=tuple(warnings or []),
            recommendations=tuple(recommendations or []),
        )

        # --- optional disk write ---
        if output_path is not None:
            try:
                os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
                with open(output_path, "w", encoding="utf-8") as fh:
                    fh.write(report.to_markdown())
                _LOG.info("Report written to %s", output_path)
            except OSError as exc:
                raise ReportGenerationException(
                    f"Failed to write report to {output_path!r}: {exc}"
                ) from exc

        self._dispatcher.publish(
            _event(
                "research.report.generated",
                {
                    "report_id": report.report_id,
                    "hypothesis_id": hypothesis_id,
                    "experiment_id": experiment_id,
                    "evidence_id": evidence_id,
                    "validation_id": validation_id,
                },
            )
        )
        _LOG.info("Research report generated: %s", report.report_id)
        return report

    # ------------------------------------------------------------------
    # Read helpers
    # ------------------------------------------------------------------

    def get_hypothesis(self, hypothesis_id: str) -> Hypothesis:
        """Return the hypothesis with *hypothesis_id*.

        Raises
        ------
        HypothesisNotFoundException
        """
        if hypothesis_id not in self._hypotheses:
            raise HypothesisNotFoundException(hypothesis_id)
        return self._hypotheses[hypothesis_id]

    def list_hypotheses(self) -> list[Hypothesis]:
        """Return all registered hypotheses."""
        return list(self._hypotheses.values())

    def get_experiment_result(self, experiment_id: str) -> ExperimentResult | None:
        """Return the cached execution result for *experiment_id*, or None."""
        return self._results.get(experiment_id)

    def get_validation(self, validation_id: str) -> Validation:
        """Return the validation with *validation_id* from the registry."""
        return self._val_registry.get(validation_id)

    # ------------------------------------------------------------------
    # Properties (read-only access to sub-components)
    # ------------------------------------------------------------------

    @property
    def dispatcher(self) -> EventDispatcher:
        """The shared kernel event dispatcher."""
        return self._dispatcher

    @property
    def experiment_registry(self) -> ExperimentRegistry:
        """The underlying experiment registry."""
        return self._exp_registry

    @property
    def validation_registry(self) -> ValidationRegistry:
        """The underlying validation registry."""
        return self._val_registry

    @property
    def evidence_store(self) -> EvidenceStore:
        """The underlying evidence store."""
        return self._evidence_store

    def __repr__(self) -> str:
        return (
            f"ResearchWorkspace("
            f"hypotheses={len(self._hypotheses)}, "
            f"experiments={len(self._exp_registry)}, "
            f"validations={len(self._val_registry)}"
            f")"
        )


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _event(event_type: str, payload: dict[str, Any]) -> Any:
    from kernel.events import Event

    return Event(
        event_type=event_type,
        source="quantlab.research.workspace",
        payload=payload,
    )

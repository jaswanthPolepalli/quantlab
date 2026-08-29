"""
quantlab_research
==================
QuantLab Research Workspace – public API surface.

Orchestrates the complete scientific workflow:

    Hypothesis → Experiment → Evidence → Validation → Research Report

The workspace delegates to the existing platform packages and provides
no duplicate logic.

Quick start
-----------
::

    from quantlab_research import ResearchWorkspace
    from quantlab_validation.validation_request import ValidationType

    workspace = ResearchWorkspace("/tmp/my-evidence")

    hypothesis = workspace.create_hypothesis(
        title="SMA crossover outperforms buy-and-hold",
        description="20/50 day SMA crossover on SPY daily data.",
        author="researcher@quantlab.io",
        expected_outcomes=["Sharpe > 1.0"],
        success_criteria=["Sharpe ratio >= 1.0", "Max drawdown <= 15%"],
    )

    experiment = workspace.create_experiment(
        hypothesis_id=hypothesis.id,
        name="SMA-Crossover-v1",
        description="Controlled SMA crossover experiment.",
        dataset_version="SPY-daily-v2",
        configuration_version="cfg-1.0",
        git_commit="abc1234",
        parameters={"fast_window": 20, "slow_window": 50},
    )

    def run_fn(exp):
        return {"sharpe_ratio": 1.42, "max_drawdown": -0.08}

    result   = workspace.execute_experiment(experiment.experiment_id, run_fn)
    evidence = workspace.store_evidence(experiment.experiment_id, result)
    validation = workspace.run_validation(
        experiment.experiment_id,
        evidence.evidence_id,
        ValidationType.WALK_FORWARD,
        requested_by="researcher@quantlab.io",
    )
    report = workspace.generate_report(
        hypothesis_id=hypothesis.id,
        experiment_id=experiment.experiment_id,
        evidence_id=evidence.evidence_id,
        validation_id=validation.validation_id,
        conclusions=["Hypothesis supported."],
        recommendations=["Extend to 10-year window."],
    )
    print(report.to_markdown())

See ``README.md`` for full documentation.
"""

from __future__ import annotations

from quantlab_research.exceptions import (
    ExperimentNotExecutedException,
    HypothesisNotFoundException,
    ReportGenerationException,
    ResearchWorkspaceException,
    WorkspaceConfigurationException,
)
from quantlab_research.report import (
    EvidenceSummaryRecord,
    ResearchReport,
    ResearchReportRenderer,
    ValidationSummaryRecord,
)
from quantlab_research.version import __version__, __version_info__
from quantlab_research.workspace import ResearchWorkspace

__all__ = [
    # Core orchestrator
    "ResearchWorkspace",
    # Report
    "ResearchReport",
    "ResearchReportRenderer",
    "EvidenceSummaryRecord",
    "ValidationSummaryRecord",
    # Exceptions
    "ResearchWorkspaceException",
    "HypothesisNotFoundException",
    "ExperimentNotExecutedException",
    "ReportGenerationException",
    "WorkspaceConfigurationException",
    # Version
    "__version__",
    "__version_info__",
]

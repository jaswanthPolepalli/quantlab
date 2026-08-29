"""
quantlab_research.report
==========================
ResearchReport domain model and Markdown renderer.

A ResearchReport captures the complete, structured outcome of a research
cycle: hypothesis, experiment metadata, evidence summary, validation
summary, conclusions, warnings, and recommendations.

The renderer produces a single Markdown document suitable for archiving,
review, or publication.  No external dependencies beyond the stdlib and
pydantic are used.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field

from quantlab_experiments.experiment import Experiment
from quantlab_experiments.hypothesis import Hypothesis
from quantlab_experiments.result import ExperimentResult
from quantlab_validation.validation import Validation


# ---------------------------------------------------------------------------
# Value objects
# ---------------------------------------------------------------------------


class EvidenceSummaryRecord(BaseModel):
    """Lightweight evidence summary embedded in the report."""

    model_config = {"frozen": True}

    evidence_id: str
    experiment_id: str
    hypothesis_id: str
    dataset_version: str
    configuration_version: str
    git_commit: str
    metrics: dict[str, float] = Field(default_factory=dict)
    tags: tuple[str, ...] = Field(default_factory=tuple)
    version: int = 1
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        data = self.model_dump()
        data["tags"] = list(self.tags)
        return data


class ValidationSummaryRecord(BaseModel):
    """Lightweight validation summary embedded in the report."""

    model_config = {"frozen": True}

    validation_id: str
    validation_type: str
    status: str
    confidence_score: float | None = None
    warnings: tuple[str, ...] = Field(default_factory=tuple)
    errors: tuple[str, ...] = Field(default_factory=tuple)
    metrics: dict[str, Any] = Field(default_factory=dict)
    recommendations: tuple[str, ...] = Field(default_factory=tuple)
    summary: str = ""

    def to_dict(self) -> dict[str, Any]:
        data = self.model_dump()
        data["warnings"] = list(self.warnings)
        data["errors"] = list(self.errors)
        data["recommendations"] = list(self.recommendations)
        return data


class ResearchReport(BaseModel):
    """Complete research report capturing one full scientific cycle.

    Attributes
    ----------
    report_id:
        Globally unique identifier (UUID v4).
    generated_at:
        UTC timestamp of report generation.
    hypothesis:
        The hypothesis being tested.
    experiment:
        The experiment that was executed.
    experiment_result:
        Execution outcome of the experiment.
    evidence_summary:
        Summary of evidence stored from the experiment.
    validation_summary:
        Summary of the validation run.
    conclusions:
        Researcher-authored conclusion statements.
    warnings:
        Non-fatal issues collected across the research cycle.
    recommendations:
        Actionable items for follow-up research.
    """

    model_config = {"frozen": True}

    report_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    generated_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    hypothesis: Hypothesis
    experiment: Experiment
    experiment_result: ExperimentResult
    evidence_summary: EvidenceSummaryRecord
    validation_summary: ValidationSummaryRecord
    conclusions: tuple[str, ...] = Field(default_factory=tuple)
    warnings: tuple[str, ...] = Field(default_factory=tuple)
    recommendations: tuple[str, ...] = Field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        return {
            "report_id": self.report_id,
            "generated_at": self.generated_at.isoformat(),
            "hypothesis": self.hypothesis.to_dict(),
            "experiment": self.experiment.to_dict(),
            "experiment_result": self.experiment_result.to_dict(),
            "evidence_summary": self.evidence_summary.to_dict(),
            "validation_summary": self.validation_summary.to_dict(),
            "conclusions": list(self.conclusions),
            "warnings": list(self.warnings),
            "recommendations": list(self.recommendations),
        }

    def to_markdown(self) -> str:
        """Render the report as a Markdown document."""
        return ResearchReportRenderer().render(self)

    def __repr__(self) -> str:
        return (
            f"ResearchReport("
            f"report_id={self.report_id!r}, "
            f"hypothesis={self.hypothesis.title!r}, "
            f"generated_at={self.generated_at.isoformat()!r}"
            f")"
        )


# ---------------------------------------------------------------------------
# Markdown renderer
# ---------------------------------------------------------------------------


def _section(level: int, title: str, body: str) -> str:
    hashes = "#" * level
    return f"{hashes} {title}\n\n{body.strip()}\n"


def _md_table(headers: list[str], rows: list[list[str]]) -> str:
    sep = "| " + " | ".join("---" for _ in headers) + " |"
    header_row = "| " + " | ".join(headers) + " |"
    data_rows = "\n".join("| " + " | ".join(row) + " |" for row in rows)
    return "\n".join(filter(None, [header_row, sep, data_rows]))


def _bullet_list(items: tuple[str, ...] | list[str], prefix: str = "- ") -> str:
    if not items:
        return "_None._"
    return "\n".join(f"{prefix}{item}" for item in items)


def _fmt_ts(dt: datetime | None) -> str:
    return dt.isoformat() if dt is not None else "—"


def _fmt_dur(seconds: float | None) -> str:
    if seconds is None:
        return "—"
    if seconds < 1.0:
        return f"{seconds * 1000:.1f} ms"
    return f"{seconds:.3f} s"


def _status_badge(status: str) -> str:
    colours: dict[str, str] = {
        "COMPLETED": "brightgreen",
        "PASSED": "brightgreen",
        "WARNING": "yellow",
        "FAILED": "red",
        "CANCELLED": "lightgrey",
        "RUNNING": "blue",
        "QUEUED": "yellow",
        "CREATED": "lightblue",
    }
    colour = colours.get(status, "grey")
    encoded = status.replace("-", "--").replace(" ", "_")
    return f"![status](https://img.shields.io/badge/status-{encoded}-{colour})"


class ResearchReportRenderer:
    """Converts a :class:`ResearchReport` into a Markdown document."""

    def render(self, report: ResearchReport) -> str:
        """Render *report* as Markdown."""
        parts: list[str] = [
            self._title(report),
            self._toc(),
            self._hypothesis_section(report),
            self._experiment_section(report),
            self._evidence_section(report),
            self._validation_section(report),
            self._conclusions_section(report),
            self._warnings_section(report),
            self._recommendations_section(report),
            self._footer(report),
        ]
        return "\n\n".join(p.strip() for p in parts if p.strip()) + "\n"

    # ------------------------------------------------------------------
    # Section builders
    # ------------------------------------------------------------------

    def _title(self, report: ResearchReport) -> str:
        exp_badge = _status_badge(report.experiment_result.status.value)
        val_badge = _status_badge(report.validation_summary.status)
        return (
            f"# Research Report\n\n"
            f"{exp_badge} {val_badge}\n\n"
            f"**Report ID:** `{report.report_id}`  \n"
            f"**Generated:** {report.generated_at.isoformat()}  \n"
            f"**Experiment:** {report.experiment.name}  \n"
            f"**Hypothesis:** {report.hypothesis.title}"
        )

    def _toc(self) -> str:
        return (
            "## Table of Contents\n\n"
            "1. [Hypothesis](#hypothesis)\n"
            "2. [Experiment Metadata](#experiment-metadata)\n"
            "3. [Evidence Summary](#evidence-summary)\n"
            "4. [Validation Summary](#validation-summary)\n"
            "5. [Conclusions](#conclusions)\n"
            "6. [Warnings](#warnings)\n"
            "7. [Recommendations](#recommendations)"
        )

    def _hypothesis_section(self, report: ResearchReport) -> str:
        h = report.hypothesis
        rows: list[list[str]] = [
            ["ID", f"`{h.id}`"],
            ["Title", h.title],
            ["Author", h.author],
            ["Created", h.created_at.isoformat()],
        ]
        table = _md_table(["Field", "Value"], rows)
        body_parts = [table, "", h.description]
        if h.assumptions:
            body_parts += ["", "**Assumptions:**", _bullet_list(h.assumptions)]
        if h.expected_outcomes:
            body_parts += ["", "**Expected Outcomes:**", _bullet_list(h.expected_outcomes)]
        if h.success_criteria:
            body_parts += ["", "**Success Criteria:**", _bullet_list(h.success_criteria)]
        return _section(2, "Hypothesis", "\n".join(body_parts))

    def _experiment_section(self, report: ResearchReport) -> str:
        e = report.experiment
        r = report.experiment_result
        rows = [
            ["Experiment ID", f"`{e.experiment_id}`"],
            ["Hypothesis ID", f"`{e.hypothesis_id}`"],
            ["Name", e.name],
            ["Dataset Version", e.dataset_version],
            ["Configuration Version", e.configuration_version],
            ["Git Commit", f"`{e.git_commit}`"],
            ["Random Seed", str(e.random_seed)],
            ["Status", r.status.value],
            ["Start Time", _fmt_ts(r.start_time)],
            ["End Time", _fmt_ts(r.end_time)],
            ["Duration", _fmt_dur(r.duration)],
        ]
        body = _md_table(["Field", "Value"], rows)
        if e.parameters:
            param_rows = [[k, f"`{v!r}`"] for k, v in sorted(e.parameters.items())]
            body += "\n\n**Parameters:**\n\n" + _md_table(["Parameter", "Value"], param_rows)
        if r.metrics:
            metric_rows = [[k, f"{v:.6g}"] for k, v in sorted(r.metrics.items())]
            body += "\n\n**Metrics:**\n\n" + _md_table(["Metric", "Value"], metric_rows)
        if r.errors:
            body += "\n\n**Errors:**\n\n" + _bullet_list(tuple(r.errors), prefix="> ❌  ")
        if r.warnings:
            body += "\n\n**Warnings:**\n\n" + _bullet_list(tuple(r.warnings), prefix="> ⚠️  ")
        return _section(2, "Experiment Metadata", body)

    def _evidence_section(self, report: ResearchReport) -> str:
        ev = report.evidence_summary
        rows = [
            ["Evidence ID", f"`{ev.evidence_id}`"],
            ["Experiment ID", f"`{ev.experiment_id}`"],
            ["Hypothesis ID", f"`{ev.hypothesis_id}`"],
            ["Dataset Version", ev.dataset_version],
            ["Configuration Version", ev.configuration_version],
            ["Git Commit", f"`{ev.git_commit}`"],
            ["Version", str(ev.version)],
            ["Tags", ", ".join(ev.tags) if ev.tags else "—"],
        ]
        body = _md_table(["Field", "Value"], rows)
        if ev.metrics:
            metric_rows = [[k, f"{v:.6g}"] for k, v in sorted(ev.metrics.items())]
            body += "\n\n**Metrics:**\n\n" + _md_table(["Metric", "Value"], metric_rows)
        if ev.notes:
            body += f"\n\n**Notes:** {ev.notes}"
        return _section(2, "Evidence Summary", body)

    def _validation_section(self, report: ResearchReport) -> str:
        v = report.validation_summary
        rows = [
            ["Validation ID", f"`{v.validation_id}`"],
            ["Type", v.validation_type],
            ["Status", v.status],
            ["Confidence Score", f"{v.confidence_score:.4f}" if v.confidence_score is not None else "—"],
        ]
        body = _md_table(["Field", "Value"], rows)
        if v.metrics:
            metric_rows = [[k, str(val)] for k, val in sorted(v.metrics.items())]
            body += "\n\n**Metrics:**\n\n" + _md_table(["Metric", "Value"], metric_rows)
        if v.summary:
            body += f"\n\n**Summary:** {v.summary}"
        if v.warnings:
            body += "\n\n**Warnings:**\n\n" + _bullet_list(v.warnings, prefix="> ⚠️  ")
        if v.errors:
            body += "\n\n**Errors:**\n\n" + _bullet_list(v.errors, prefix="> ❌  ")
        if v.recommendations:
            body += "\n\n**Recommendations:**\n\n" + _bullet_list(v.recommendations)
        return _section(2, "Validation Summary", body)

    def _conclusions_section(self, report: ResearchReport) -> str:
        return _section(2, "Conclusions", _bullet_list(report.conclusions))

    def _warnings_section(self, report: ResearchReport) -> str:
        return _section(2, "Warnings", _bullet_list(report.warnings, prefix="> ⚠️  "))

    def _recommendations_section(self, report: ResearchReport) -> str:
        return _section(2, "Recommendations", _bullet_list(report.recommendations))

    def _footer(self, report: ResearchReport) -> str:
        return (
            "---\n\n"
            f"_Research Report generated by QuantLab Research Workspace "
            f"at {report.generated_at.isoformat()}_"
        )

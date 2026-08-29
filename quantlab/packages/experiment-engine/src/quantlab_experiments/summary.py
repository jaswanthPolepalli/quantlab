"""
quantlab_experiments.summary
==============================
Markdown summary generator for experiment results.

Generates a complete, human-readable Markdown report for an experiment
execution in under 50ms (for standard metadata volumes).

Includes
--------
- Experiment metadata
- Hypothesis details (when provided)
- Parameters
- Execution duration
- Results and metrics
- Warnings
- Errors
- Artifacts produced
- Execution environment
"""

from __future__ import annotations

import textwrap
from datetime import datetime
from typing import Any

from quantlab_experiments.experiment import Experiment
from quantlab_experiments.hypothesis import Hypothesis
from quantlab_experiments.result import ExperimentResult


def _fmt_ts(dt: datetime | None) -> str:
    """Format a datetime as an ISO 8601 string, or '—' if None."""
    return dt.isoformat() if dt is not None else "—"


def _fmt_duration(seconds: float | None) -> str:
    """Format duration in seconds as a readable string."""
    if seconds is None:
        return "—"
    if seconds < 1.0:
        return f"{seconds * 1000:.1f} ms"
    return f"{seconds:.3f} s"


def _md_table(headers: list[str], rows: list[list[str]]) -> str:
    """Render a simple Markdown table."""
    sep = "| " + " | ".join("---" for _ in headers) + " |"
    header_row = "| " + " | ".join(headers) + " |"
    data_rows = "\n".join("| " + " | ".join(row) + " |" for row in rows)
    return "\n".join(filter(None, [header_row, sep, data_rows]))


def _section(title: str, body: str) -> str:
    """Render a Markdown section."""
    return f"## {title}\n\n{body.strip()}\n"


class SummaryGenerator:
    """Generates Markdown summaries for experiment results.

    Usage
    -----
    ::

        generator = SummaryGenerator()
        md = generator.generate(experiment, result)
        print(md)
    """

    def generate(
        self,
        experiment: Experiment,
        result: ExperimentResult,
        *,
        hypothesis: Hypothesis | None = None,
    ) -> str:
        """Generate a full Markdown summary.

        Parameters
        ----------
        experiment:
            The experiment whose results are being summarised.
        result:
            The execution result.
        hypothesis:
            Optional hypothesis.  When provided, hypothesis details are
            included in the report.

        Returns
        -------
        str
            A multi-section Markdown document.
        """
        sections: list[str] = []

        sections.append(self._header(experiment, result))
        sections.append(self._metadata_section(experiment, result))

        if hypothesis is not None:
            sections.append(self._hypothesis_section(hypothesis))

        sections.append(self._parameters_section(experiment))
        sections.append(self._execution_section(result))

        if result.metrics:
            sections.append(self._metrics_section(result))

        if result.warnings:
            sections.append(self._warnings_section(result))

        if result.errors:
            sections.append(self._errors_section(result))

        if result.artifacts:
            sections.append(self._artifacts_section(result))

        if result.artifacts:
            sections.append(self._environment_section(result))

        sections.append(self._footer())

        return "\n\n".join(s.strip() for s in sections if s.strip()) + "\n"

    # ------------------------------------------------------------------
    # Section builders
    # ------------------------------------------------------------------

    def _header(self, experiment: Experiment, result: ExperimentResult) -> str:
        status_badge = _status_badge(result.status.value)
        return textwrap.dedent(f"""\
            # Experiment Report: {experiment.name}

            {status_badge}

            **Experiment ID:** `{experiment.experiment_id}`
            **Hypothesis ID:** `{experiment.hypothesis_id}`
            **Created:** {_fmt_ts(experiment.created_at)}
        """)

    def _metadata_section(self, experiment: Experiment, result: ExperimentResult) -> str:
        rows = [
            ["Name", experiment.name],
            ["Description", experiment.description],
            ["Dataset Version", experiment.dataset_version],
            ["Configuration Version", experiment.configuration_version],
            ["Git Commit", f"`{experiment.git_commit}`"],
            ["Random Seed", str(experiment.random_seed)],
            ["Final Status", result.status.value],
        ]
        table = _md_table(["Field", "Value"], rows)
        return _section("Experiment Metadata", table)

    def _hypothesis_section(self, hypothesis: Hypothesis) -> str:
        lines = [
            f"**Title:** {hypothesis.title}",
            f"**Author:** {hypothesis.author}",
            f"**ID:** `{hypothesis.id}`",
            "",
            hypothesis.description,
        ]
        if hypothesis.assumptions:
            lines += ["", "**Assumptions:**"]
            lines += [f"- {a}" for a in hypothesis.assumptions]
        if hypothesis.expected_outcomes:
            lines += ["", "**Expected Outcomes:**"]
            lines += [f"- {o}" for o in hypothesis.expected_outcomes]
        if hypothesis.success_criteria:
            lines += ["", "**Success Criteria:**"]
            lines += [f"- {c}" for c in hypothesis.success_criteria]
        return _section("Hypothesis", "\n".join(lines))

    def _parameters_section(self, experiment: Experiment) -> str:
        if not experiment.parameters:
            return _section("Parameters", "_No parameters defined._")
        rows = [[k, f"`{v!r}`"] for k, v in sorted(experiment.parameters.items())]
        return _section("Parameters", _md_table(["Parameter", "Value"], rows))

    def _execution_section(self, result: ExperimentResult) -> str:
        rows = [
            ["Start Time", _fmt_ts(result.start_time)],
            ["End Time", _fmt_ts(result.end_time)],
            ["Duration", _fmt_duration(result.duration)],
            ["Notes", "; ".join(result.notes) if result.notes else "—"],
        ]
        return _section("Execution", _md_table(["Field", "Value"], rows))

    def _metrics_section(self, result: ExperimentResult) -> str:
        rows = [[k, f"{v:.6g}"] for k, v in sorted(result.metrics.items())]
        return _section("Metrics", _md_table(["Metric", "Value"], rows))

    def _warnings_section(self, result: ExperimentResult) -> str:
        body = "\n".join(f"> ⚠️  {w}" for w in result.warnings)
        return _section("Warnings", body)

    def _errors_section(self, result: ExperimentResult) -> str:
        body = "\n".join(f"> ❌  {e}" for e in result.errors)
        return _section("Errors", body)

    def _artifacts_section(self, result: ExperimentResult) -> str:
        lines: list[str] = []
        for i, artifact in enumerate(result.artifacts, start=1):
            lines.append(f"### Artifact {i}")
            rows = [
                ["Configuration Version", artifact.configuration_version],
                ["Dataset Version", artifact.dataset_version],
                ["Git Commit", f"`{artifact.git_commit}`"],
                ["Random Seed", str(artifact.random_seed)],
                [
                    "Execution Timestamp",
                    artifact.execution_timestamp.isoformat(),
                ],
                ["Duration", _fmt_duration(artifact.execution_duration_seconds)],
            ]
            if artifact.feature_versions:
                fv = "; ".join(f"{k}={v}" for k, v in sorted(artifact.feature_versions.items()))
                rows.append(["Feature Versions", fv])
            lines.append(_md_table(["Field", "Value"], rows))
            if artifact.extra:
                lines.append("\n**Extra:**")
                lines += [f"- `{k}`: `{v!r}`" for k, v in sorted(artifact.extra.items())]
        return _section("Artifacts", "\n\n".join(lines))

    def _environment_section(self, result: ExperimentResult) -> str:
        if not result.artifacts:
            return ""
        env = result.artifacts[0].environment
        rows = [
            ["Python Version", env.python_version.split()[0]],
            ["Implementation", env.python_implementation],
            ["OS", env.platform_system],
            ["OS Release", env.platform_release],
            ["Machine", env.platform_machine],
            ["Hostname", env.platform_node],
            ["Captured At", env.captured_at.isoformat()],
        ]
        return _section("Environment", _md_table(["Field", "Value"], rows))

    def _footer(self) -> str:
        from datetime import UTC

        now = datetime.now(tz=UTC).isoformat()
        return f"---\n\n_Report generated by QuantLab Experiment Engine at {now}_"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _status_badge(status: str) -> str:
    colours: dict[str, str] = {
        "COMPLETED": "brightgreen",
        "RUNNING": "blue",
        "FAILED": "red",
        "CANCELLED": "lightgrey",
        "QUEUED": "yellow",
        "REGISTERED": "orange",
        "CREATED": "lightblue",
    }
    colour = colours.get(status, "grey")
    encoded = status.replace("-", "--").replace(" ", "_")
    return f"![status](https://img.shields.io/badge/status-{encoded}-{colour})"


def generate_summary(
    experiment: Experiment,
    result: ExperimentResult,
    *,
    hypothesis: Hypothesis | None = None,
) -> str:
    """Module-level convenience wrapper for :class:`SummaryGenerator`.

    Parameters
    ----------
    experiment:
        The experiment to summarise.
    result:
        The execution result.
    hypothesis:
        Optional hypothesis for enriched output.

    Returns
    -------
    str
        Markdown summary document.
    """
    return SummaryGenerator().generate(experiment, result, hypothesis=hypothesis)

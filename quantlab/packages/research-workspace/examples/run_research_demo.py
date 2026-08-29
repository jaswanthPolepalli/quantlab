#!/usr/bin/env python3
"""
run_research_demo.py
=====================
End-to-end demonstration of the QuantLab Research Workspace.

Workflow demonstrated
---------------------
1. Create a hypothesis
2. Register an experiment
3. Execute it
4. Store evidence
5. Run validation
6. Generate a final Markdown report

Usage
-----
::

    cd quantlab/packages/research-workspace
    pip install -e . --find-links ../kernel --find-links ../experiment-engine \
                       --find-links ../evidence-store --find-links ../validation-engine
    python examples/run_research_demo.py

Or from the project root::

    python -m examples.run_research_demo
"""

from __future__ import annotations

import os
import sys
import tempfile

# ---------------------------------------------------------------------------
# Ensure src/ on path when running directly from the examples/ folder
# ---------------------------------------------------------------------------
_here = os.path.dirname(os.path.abspath(__file__))
_src = os.path.join(_here, "..", "src")
if _src not in sys.path:
    sys.path.insert(0, _src)

from quantlab_research import ResearchWorkspace
from quantlab_validation.validation_request import ValidationType
from quantlab_validation.validation_result import ValidationResult
from quantlab_validation.validation_status import ValidationStatus


# ---------------------------------------------------------------------------
# Demo helpers
# ---------------------------------------------------------------------------


def _divider(label: str) -> None:
    width = 60
    print("\n" + "=" * width)
    print(f"  {label}")
    print("=" * width)


def _sma_crossover_fn(exp):
    """
    Simulated SMA crossover strategy backtest.

    In a real system this would import data, apply the strategy,
    and compute real metrics.  Here we return fixed values to keep
    the demo self-contained.
    """
    fast = exp.parameters.get("fast_window", 20)
    slow = exp.parameters.get("slow_window", 50)
    print(f"  [experiment] Running SMA({fast}/{slow}) crossover backtest…")
    return {
        "sharpe_ratio": 1.42,
        "max_drawdown": -0.08,
        "annualised_return": 0.127,
        "win_rate": 0.61,
        "total_trades": 47,
    }


def _walk_forward_fn(validation):
    """
    Simulated walk-forward validation.

    Returns a ValidationResult with a confidence score, warnings, and
    recommendations.
    """
    print(f"  [validation] Running walk-forward on validation {validation.validation_id[:8]}…")
    return ValidationResult(
        validation_id=validation.validation_id,
        overall_status=ValidationStatus.PASSED,
        confidence_score=0.87,
        warnings=("Small out-of-sample period (< 1 year).",),
        metrics={
            "oos_sharpe": 1.21,
            "oos_max_drawdown": -0.09,
            "train_sharpe": 1.42,
        },
        recommendations=(
            "Extend out-of-sample window to at least 2 years.",
            "Test on additional market regimes (bear / sideways).",
        ),
        summary=(
            "Walk-forward validation passed.  "
            "OOS Sharpe of 1.21 is within acceptable range.  "
            "Consider extending test window."
        ),
    )


# ---------------------------------------------------------------------------
# Main demo
# ---------------------------------------------------------------------------


def run_demo(output_dir: str | None = None) -> None:
    """Run the full research workflow demonstration."""

    output_dir = output_dir or tempfile.mkdtemp(prefix="quantlab_research_demo_")
    evidence_root = os.path.join(output_dir, "evidence")
    report_path = os.path.join(output_dir, "reports", "sma_crossover_report.md")

    print("\n  QuantLab Research Workspace – End-to-End Demo")
    print(f"  Output directory : {output_dir}")

    # ── 0. Initialise workspace ─────────────────────────────────────────
    _divider("0. Initialising Research Workspace")
    workspace = ResearchWorkspace(evidence_root)
    print(f"  {workspace}")

    # ── 1. Create hypothesis ────────────────────────────────────────────
    _divider("1. create_hypothesis()")
    hypothesis = workspace.create_hypothesis(
        title="SMA crossover outperforms buy-and-hold on SPY",
        description=(
            "A 20/50 day simple moving average crossover strategy applied to "
            "SPY daily OHLCV data will produce risk-adjusted returns superior "
            "to a passive buy-and-hold position over a 5-year evaluation window."
        ),
        author="researcher@quantlab.io",
        tags=["sma", "crossover", "spy", "equity"],
        assumptions=[
            "Transaction costs are negligible (< 0.05 %).",
            "No look-ahead bias in signal generation.",
            "Strategy is executed at next-day open.",
        ],
        expected_outcomes=[
            "Sharpe ratio >= 1.0",
            "Maximum drawdown <= 15 %",
            "Win rate >= 55 %",
        ],
        success_criteria=[
            "Sharpe ratio >= 1.0 in both in-sample and out-of-sample windows.",
            "Maximum drawdown does not exceed 15 %.",
            "Walk-forward validation passes with confidence score >= 0.80.",
        ],
    )
    print(f"  Hypothesis ID : {hypothesis.id}")
    print(f"  Title         : {hypothesis.title}")

    # ── 2. Create experiment ────────────────────────────────────────────
    _divider("2. create_experiment()")
    experiment = workspace.create_experiment(
        hypothesis_id=hypothesis.id,
        name="SMA-Crossover-v1",
        description=(
            "Controlled experiment for the 20/50 SMA crossover strategy "
            "on SPY daily data from 2018-01-01 to 2023-12-31."
        ),
        dataset_version="SPY-daily-2018-2023-v1.0",
        configuration_version="cfg-sma-crossover-1.0",
        git_commit="abc1234def5678",
        parameters={
            "fast_window": 20,
            "slow_window": 50,
            "position_size": 1.0,
            "commission_bps": 5,
        },
        feature_versions={"sma_20": "v1.0", "sma_50": "v1.0"},
        random_seed=42,
    )
    print(f"  Experiment ID : {experiment.experiment_id}")
    print(f"  Status        : {experiment.status.value}")

    # ── 3. Execute experiment ───────────────────────────────────────────
    _divider("3. execute_experiment()")
    result = workspace.execute_experiment(
        experiment.experiment_id,
        _sma_crossover_fn,
        notes=["Initial baseline run – no transaction costs."],
    )
    print(f"  Status   : {result.status.value}")
    print(f"  Duration : {result.duration:.4f} s")
    print("  Metrics  :")
    for k, v in sorted(result.metrics.items()):
        print(f"    {k:<25}: {v:.4g}")

    # ── 4. Store evidence ───────────────────────────────────────────────
    _divider("4. store_evidence()")
    evidence = workspace.store_evidence(
        experiment.experiment_id,
        result,
        notes=(
            "Baseline run with fixed parameters.  "
            "No transaction costs applied.  "
            "Dataset covers 2018–2023."
        ),
        tags=["baseline", "spy", "sma-crossover"],
        artifacts={"backtest_chart": "/reports/sma_crossover_chart.png"},
    )
    print(f"  Evidence ID : {evidence.evidence_id}")
    print(f"  Version     : {evidence.version}")
    print(f"  Checksum    : {evidence.checksum[:16]}…")

    # ── 5. Run validation ───────────────────────────────────────────────
    _divider("5. run_validation()")
    validation = workspace.run_validation(
        experiment.experiment_id,
        evidence.evidence_id,
        ValidationType.WALK_FORWARD,
        requested_by="researcher@quantlab.io",
        parameters={"window": 252, "step": 21, "min_train_periods": 504},
        validation_fn=_walk_forward_fn,
    )
    print(f"  Validation ID    : {validation.validation_id}")
    print(f"  Status           : {validation.status.value}")
    print(f"  Confidence Score : {validation.result.confidence_score:.2f}")
    print(f"  OOS Sharpe       : {validation.result.metrics.get('oos_sharpe', 'N/A')}")

    # ── 6. Generate report ──────────────────────────────────────────────
    _divider("6. generate_report()")
    report = workspace.generate_report(
        hypothesis_id=hypothesis.id,
        experiment_id=experiment.experiment_id,
        evidence_id=evidence.evidence_id,
        validation_id=validation.validation_id,
        conclusions=[
            "The 20/50 SMA crossover hypothesis is SUPPORTED by the evidence.",
            "In-sample Sharpe of 1.42 exceeds the success criterion of 1.0.",
            "Walk-forward OOS Sharpe of 1.21 confirms the strategy generalises.",
            "Maximum drawdown of -8 % is well below the 15 % threshold.",
            "Win rate of 61 % satisfies the 55 % minimum success criterion.",
        ],
        warnings=[
            "Out-of-sample window covers < 1 year; results may not be robust.",
            "Transaction costs were not included in this baseline run.",
            "Strategy has not been tested on bear-market or sideways regimes.",
        ],
        recommendations=[
            "Extend out-of-sample window to at least 2 years before production.",
            "Re-run with realistic transaction costs (5–10 bps per trade).",
            "Test on additional instruments (QQQ, IWM) for universality.",
            "Apply regime detection to avoid trading in low-momentum environments.",
        ],
        output_path=report_path,
    )

    print(f"  Report ID      : {report.report_id}")
    print(f"  Generated at   : {report.generated_at.isoformat()}")
    print(f"  Report written : {report_path}")

    # ── Preview ─────────────────────────────────────────────────────────
    _divider("Preview (first 30 lines of Markdown report)")
    md = report.to_markdown()
    for i, line in enumerate(md.splitlines()[:30], 1):
        print(f"  {i:>3} | {line}")
    print("       … (truncated)")

    _divider("Demo complete")
    print(f"  Full report available at: {report_path}\n")
    return report


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="QuantLab Research Workspace – end-to-end demo"
    )
    parser.add_argument(
        "--output-dir",
        metavar="DIR",
        default=None,
        help="Directory for evidence and reports (default: system temp dir)",
    )
    args = parser.parse_args()
    run_demo(output_dir=args.output_dir)

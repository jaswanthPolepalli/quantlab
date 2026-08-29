#!/usr/bin/env python3
"""
run_research_demo.py  (project-root convenience wrapper)
=========================================================
Delegates to examples/run_research_demo.py.

Usage::

    cd quantlab/packages/research-workspace
    python run_research_demo.py [--output-dir /tmp/my-research]
"""

from __future__ import annotations

import sys
import os

# Add src/ to path so the package is importable without installation
_root = os.path.dirname(os.path.abspath(__file__))
for _src in [
    os.path.join(_root, "src"),
    os.path.join(_root, "..", "kernel", "src"),
    os.path.join(_root, "..", "experiment-engine", "src"),
    os.path.join(_root, "..", "evidence-store", "src"),
    os.path.join(_root, "..", "validation-engine", "src"),
]:
    if _src not in sys.path:
        sys.path.insert(0, _src)

from examples.run_research_demo import run_demo  # noqa: E402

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

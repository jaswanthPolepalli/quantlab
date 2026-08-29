"""
quantlab_reporting
==================
Public API for the QuantLab Markdown-report generation package.

Typical usage
-------------
::

    from quantlab_reporting import MarkdownReporter, ReportContext
    from kernel.events import EventDispatcher

    dispatcher = EventDispatcher()
    reporter = MarkdownReporter(dispatcher=dispatcher)
    reporter.generate(ctx, output_path="reports/run.md")

Events emitted
--------------
* ``report.generated``  – published after a successful report write.
* ``report.failed``     – published when report generation raises an error.
"""

from __future__ import annotations

from quantlab_reporting.exceptions import ReportException
from quantlab_reporting.reporter import MarkdownReporter, ReportContext

__all__ = [
    "MarkdownReporter",
    "ReportContext",
    "ReportException",
]

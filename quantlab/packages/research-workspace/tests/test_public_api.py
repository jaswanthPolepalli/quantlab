"""
tests/test_public_api.py
==========================
Smoke-tests for the quantlab_research public __init__ surface.
"""

from __future__ import annotations

import quantlab_research


def test_version_string_exists():
    assert isinstance(quantlab_research.__version__, str)
    assert quantlab_research.__version__ == "1.0.0"


def test_version_info_tuple():
    assert isinstance(quantlab_research.__version_info__, tuple)
    assert len(quantlab_research.__version_info__) == 3


def test_all_exports_exist():
    for name in quantlab_research.__all__:
        assert hasattr(quantlab_research, name), f"Missing export: {name}"


def test_research_workspace_importable():
    from quantlab_research import ResearchWorkspace
    assert ResearchWorkspace is not None


def test_research_report_importable():
    from quantlab_research import ResearchReport
    assert ResearchReport is not None


def test_exceptions_importable():
    from quantlab_research import (
        ResearchWorkspaceException,
        HypothesisNotFoundException,
        ExperimentNotExecutedException,
        ReportGenerationException,
        WorkspaceConfigurationException,
    )
    for exc in [
        ResearchWorkspaceException,
        HypothesisNotFoundException,
        ExperimentNotExecutedException,
        ReportGenerationException,
        WorkspaceConfigurationException,
    ]:
        assert issubclass(exc, Exception)

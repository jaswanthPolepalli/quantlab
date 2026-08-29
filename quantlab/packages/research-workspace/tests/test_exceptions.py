"""
tests/test_exceptions.py
==========================
Tests for quantlab_research.exceptions.
"""

from __future__ import annotations

import pytest

from quantlab_research.exceptions import (
    ExperimentNotExecutedException,
    HypothesisNotFoundException,
    ReportGenerationException,
    ResearchWorkspaceException,
    WorkspaceConfigurationException,
)


class TestExceptions:
    def test_base_exception(self):
        exc = ResearchWorkspaceException("base error")
        assert "base error" in str(exc)
        assert isinstance(exc, Exception)

    def test_hypothesis_not_found(self):
        exc = HypothesisNotFoundException("hyp-123")
        assert "hyp-123" in str(exc)
        assert exc.hypothesis_id == "hyp-123"
        assert isinstance(exc, ResearchWorkspaceException)

    def test_experiment_not_executed(self):
        exc = ExperimentNotExecutedException("exp-456")
        assert "exp-456" in str(exc)
        assert exc.experiment_id == "exp-456"
        assert isinstance(exc, ResearchWorkspaceException)

    def test_report_generation(self):
        exc = ReportGenerationException("missing data")
        assert "missing data" in str(exc)
        assert exc.reason == "missing data"
        assert isinstance(exc, ResearchWorkspaceException)

    def test_workspace_configuration(self):
        exc = WorkspaceConfigurationException("bad config")
        assert "bad config" in str(exc)
        assert isinstance(exc, ResearchWorkspaceException)

    def test_hypothesis_not_found_raised(self):
        with pytest.raises(HypothesisNotFoundException) as exc_info:
            raise HypothesisNotFoundException("h-1")
        assert exc_info.value.hypothesis_id == "h-1"

    def test_experiment_not_executed_raised(self):
        with pytest.raises(ExperimentNotExecutedException) as exc_info:
            raise ExperimentNotExecutedException("e-1")
        assert exc_info.value.experiment_id == "e-1"

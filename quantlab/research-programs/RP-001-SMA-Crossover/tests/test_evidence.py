"""
Unit tests – RP-001 Evidence persistence and verification.
"""

from __future__ import annotations

import pytest

from quantlab_evidence import Evidence, EvidenceStore
from quantlab_evidence.exceptions import EvidenceAlreadyExistsException
from quantlab_research import ResearchWorkspace


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _run_through_execution(workspace: ResearchWorkspace):
    """Helper: create hypothesis + experiment + execute, return (experiment, result)."""
    h = workspace.create_hypothesis(title="t", description="d", author="a")
    exp = workspace.create_experiment(
        hypothesis_id=h.id,
        name="sma-test",
        description="desc",
        dataset_version="v1",
        configuration_version="cfg-1",
        git_commit="abc1234",
        parameters={"fast_window": 20, "slow_window": 50},
        feature_versions={"sma_20": "1.0.0", "sma_50": "1.0.0"},
    )
    result = workspace.execute_experiment(exp.experiment_id, lambda e: {"crossover_events": 7.0})
    return exp, result


# ---------------------------------------------------------------------------
# Evidence persistence
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestEvidencePersistence:
    """Tests for Evidence creation, saving, and loading via ResearchWorkspace."""

    def test_store_evidence_returns_evidence(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert isinstance(evidence, Evidence)

    def test_evidence_experiment_id_matches(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert evidence.experiment_id == exp.experiment_id

    def test_evidence_hypothesis_id_matches(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        h_id = workspace.experiment_registry.get(exp.experiment_id).hypothesis_id
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert evidence.hypothesis_id == h_id

    def test_evidence_dataset_version_matches(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert evidence.dataset_version == "v1"

    def test_evidence_feature_versions_stored(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert evidence.feature_versions.get("sma_20") == "1.0.0"
        assert evidence.feature_versions.get("sma_50") == "1.0.0"

    def test_evidence_metrics_stored(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert evidence.metrics["crossover_events"] == 7.0

    def test_evidence_tags_stored(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(
            exp.experiment_id, result, tags=["sma", "rp-001"]
        )
        assert "sma" in evidence.tags
        assert "rp-001" in evidence.tags

    def test_evidence_notes_stored(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(
            exp.experiment_id, result, notes="RP-001 run"
        )
        assert "RP-001 run" in evidence.notes

    def test_evidence_artifacts_stored(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        artifacts = {"dataset_csv": "/path/to/file.csv"}
        evidence = workspace.store_evidence(
            exp.experiment_id, result, artifacts=artifacts
        )
        assert evidence.artifacts["dataset_csv"] == "/path/to/file.csv"

    def test_evidence_version_is_one(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert evidence.version == 1

    def test_evidence_has_no_previous_version(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert evidence.previous_version_id is None


# ---------------------------------------------------------------------------
# Evidence checksum and immutability
# ---------------------------------------------------------------------------


@pytest.mark.unit
class TestEvidenceChecksumAndImmutability:
    """Tests for checksum integrity and immutability guarantees."""

    def test_checksum_verifies(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert evidence.verify_checksum() is True

    def test_checksum_is_non_empty_string(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert isinstance(evidence.checksum, str)
        assert len(evidence.checksum) == 64

    def test_evidence_loaded_from_store_checksum_valid(
        self, workspace: ResearchWorkspace
    ):
        exp, result = _run_through_execution(workspace)
        saved = workspace.store_evidence(exp.experiment_id, result)
        loaded = workspace.evidence_store.load(saved.evidence_id)
        assert loaded.verify_checksum() is True

    def test_duplicate_evidence_raises(self, workspace: ResearchWorkspace):
        """Saving an evidence record twice raises EvidenceAlreadyExistsException."""
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)

        # Manually try to save the same evidence again via the store
        with pytest.raises(EvidenceAlreadyExistsException):
            workspace.evidence_store.save(evidence)

    def test_evidence_exists_in_store(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert workspace.evidence_store.exists(evidence.evidence_id)

    def test_evidence_git_commit_stored(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert evidence.git_commit == "abc1234"

    def test_evidence_configuration_version_stored(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert evidence.configuration_version == "cfg-1"

    def test_evidence_created_at_is_timezone_aware(self, workspace: ResearchWorkspace):
        exp, result = _run_through_execution(workspace)
        evidence = workspace.store_evidence(exp.experiment_id, result)
        assert evidence.created_at.tzinfo is not None

    def test_evidence_store_count_increases(self, workspace: ResearchWorkspace):
        initial_count = workspace.evidence_store.count()
        exp, result = _run_through_execution(workspace)
        workspace.store_evidence(exp.experiment_id, result)
        assert workspace.evidence_store.count() == initial_count + 1

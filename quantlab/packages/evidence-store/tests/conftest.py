"""
Shared test fixtures for the Evidence Store test suite.
"""

from __future__ import annotations

import os
import tempfile
from datetime import UTC, datetime

import pytest

from kernel.events import EventDispatcher
from quantlab_evidence.evidence import Evidence
from quantlab_evidence.metadata import EnvironmentSnapshot
from quantlab_evidence.relationships import EvidenceRelationship, RelationshipType
from quantlab_evidence.store import EvidenceStore


# ---------------------------------------------------------------------------
# Evidence factory
# ---------------------------------------------------------------------------


def make_evidence(
    *,
    experiment_id: str = "exp-001",
    hypothesis_id: str = "hyp-001",
    dataset_version: str = "v1.0",
    configuration_version: str = "cfg-1.0",
    git_commit: str = "abc1234",
    metrics: dict | None = None,
    tags: tuple[str, ...] = (),
    notes: str = "",
    parameters: dict | None = None,
    artifacts: dict | None = None,
    feature_versions: dict | None = None,
    version: int = 1,
    previous_version_id: str | None = None,
) -> Evidence:
    """Create a minimal valid Evidence instance for testing."""
    return Evidence(
        experiment_id=experiment_id,
        hypothesis_id=hypothesis_id,
        dataset_version=dataset_version,
        configuration_version=configuration_version,
        git_commit=git_commit,
        metrics=metrics or {},
        tags=tags,
        notes=notes,
        parameters=parameters or {},
        artifacts=artifacts or {},
        feature_versions=feature_versions or {},
        version=version,
        previous_version_id=previous_version_id,
    )


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def tmp_store_dir(tmp_path):
    """Return a temporary directory path for an EvidenceStore."""
    return str(tmp_path / "evidence_store")


@pytest.fixture()
def dispatcher():
    """Return a fresh EventDispatcher."""
    return EventDispatcher()


@pytest.fixture()
def store(tmp_store_dir, dispatcher):
    """Return a fully initialised EvidenceStore backed by a temp directory."""
    return EvidenceStore(tmp_store_dir, dispatcher=dispatcher)


@pytest.fixture()
def store_no_events(tmp_store_dir):
    """Return an EvidenceStore with no dispatcher (events suppressed)."""
    return EvidenceStore(tmp_store_dir)


@pytest.fixture()
def sample_evidence():
    """Return a minimal valid Evidence record."""
    return make_evidence(
        metrics={"sharpe_ratio": 1.42, "max_drawdown": -0.08},
        tags=("production", "sma"),
        notes="Initial run",
    )


@pytest.fixture()
def sample_relationship(sample_evidence):
    """Return a relationship FROM a second record TO sample_evidence."""
    return EvidenceRelationship(
        from_evidence_id="other-id",
        to_evidence_id=sample_evidence.evidence_id,
        relationship_type=RelationshipType.SUPPORTS,
        notes="Corroborating result",
    )

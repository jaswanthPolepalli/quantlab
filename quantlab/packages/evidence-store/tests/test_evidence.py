"""
Tests for quantlab_evidence.evidence – Evidence domain model.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime, timezone

import pytest
from pydantic import ValidationError

from quantlab_evidence.evidence import Evidence, _canonical_content, _compute_checksum
from quantlab_evidence.metadata import EnvironmentSnapshot
from quantlab_evidence.relationships import EvidenceRelationship, RelationshipType

from tests.conftest import make_evidence


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


class TestEvidenceConstruction:
    def test_minimal_valid(self):
        ev = make_evidence()
        assert ev.experiment_id == "exp-001"
        assert ev.hypothesis_id == "hyp-001"
        assert ev.version == 1
        assert ev.previous_version_id is None

    def test_auto_generated_id(self):
        a = make_evidence()
        b = make_evidence()
        assert a.evidence_id != b.evidence_id

    def test_auto_generated_timestamp(self):
        ev = make_evidence()
        assert ev.created_at.tzinfo is not None

    def test_naive_timestamp_rejected(self):
        with pytest.raises(ValidationError):
            Evidence(
                experiment_id="exp-1",
                hypothesis_id="hyp-1",
                created_at=datetime(2024, 1, 1),  # naive
                dataset_version="v1",
                configuration_version="c1",
                git_commit="abc",
            )

    def test_empty_experiment_id_rejected(self):
        with pytest.raises(ValidationError):
            Evidence(
                experiment_id="",
                hypothesis_id="hyp-1",
                dataset_version="v1",
                configuration_version="c1",
                git_commit="abc",
            )

    def test_tags_stored_as_tuple(self):
        ev = make_evidence(tags=("a", "b"))
        assert isinstance(ev.tags, tuple)
        assert "a" in ev.tags

    def test_metrics_default_empty(self):
        ev = make_evidence()
        assert ev.metrics == {}

    def test_artifacts_default_empty(self):
        ev = make_evidence()
        assert ev.artifacts == {}


# ---------------------------------------------------------------------------
# Checksum
# ---------------------------------------------------------------------------


class TestEvidenceChecksum:
    def test_checksum_auto_populated(self):
        ev = make_evidence()
        assert ev.checksum != ""
        assert len(ev.checksum) == 64  # SHA-256 hex

    def test_checksum_deterministic(self):
        ev1 = Evidence(
            evidence_id="fixed-id",
            experiment_id="exp-1",
            hypothesis_id="hyp-1",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
            created_at=datetime(2024, 1, 1, tzinfo=UTC),
        )
        ev2 = Evidence(
            evidence_id="fixed-id",
            experiment_id="exp-1",
            hypothesis_id="hyp-1",
            dataset_version="v1",
            configuration_version="c1",
            git_commit="abc",
            created_at=datetime(2024, 1, 2, tzinfo=UTC),  # different ts
        )
        # Checksums should match (created_at excluded from canonical)
        assert ev1.checksum == ev2.checksum

    def test_verify_checksum_passes(self):
        ev = make_evidence()
        assert ev.verify_checksum() is True

    def test_verify_checksum_fails_on_tamper(self):
        ev = make_evidence()
        # Tamper by overriding the stored checksum
        tampered = ev.model_copy(update={"checksum": "badhash"})
        assert tampered.verify_checksum() is False

    def test_compute_checksum_function(self):
        ev = make_evidence()
        computed = _compute_checksum(ev)
        assert computed == ev.checksum


# ---------------------------------------------------------------------------
# Immutability
# ---------------------------------------------------------------------------


class TestEvidenceImmutability:
    def test_fields_are_frozen(self):
        ev = make_evidence()
        with pytest.raises(Exception):
            ev.notes = "mutated"  # type: ignore[misc]

    def test_new_version_returns_new_instance(self):
        ev = make_evidence()
        v2 = ev.new_version(notes="Updated notes")
        assert v2 is not ev
        assert v2.evidence_id != ev.evidence_id

    def test_new_version_increments_version(self):
        ev = make_evidence()
        v2 = ev.new_version()
        assert v2.version == 2

    def test_new_version_links_previous(self):
        ev = make_evidence()
        v2 = ev.new_version()
        assert v2.previous_version_id == ev.evidence_id

    def test_new_version_merges_metrics(self):
        ev = make_evidence(metrics={"sharpe": 1.0})
        v2 = ev.new_version(metrics={"max_dd": -0.1})
        assert v2.metrics == {"sharpe": 1.0, "max_dd": -0.1}

    def test_new_version_merges_parameters(self):
        ev = make_evidence(parameters={"lr": 0.01})
        v2 = ev.new_version(parameters={"epochs": 10})
        assert v2.parameters == {"lr": 0.01, "epochs": 10}

    def test_new_version_merges_artifacts(self):
        ev = make_evidence(artifacts={"model": "/path/model.pkl"})
        v2 = ev.new_version(artifacts={"report": "/path/report.html"})
        assert "model" in v2.artifacts
        assert "report" in v2.artifacts

    def test_new_version_overrides_notes(self):
        ev = make_evidence(notes="original")
        v2 = ev.new_version(notes="updated")
        assert v2.notes == "updated"

    def test_new_version_inherits_notes_if_not_provided(self):
        ev = make_evidence(notes="original")
        v2 = ev.new_version()
        assert v2.notes == "original"

    def test_new_version_overrides_tags(self):
        ev = make_evidence(tags=("a", "b"))
        v2 = ev.new_version(tags=["c"])
        assert v2.tags == ("c",)

    def test_new_version_checksum_updated(self):
        ev = make_evidence()
        v2 = ev.new_version(notes="changed")
        assert v2.checksum != ev.checksum

    def test_original_unchanged_after_new_version(self):
        ev = make_evidence(notes="original")
        ev.new_version(notes="changed")
        assert ev.notes == "original"


# ---------------------------------------------------------------------------
# Relationships
# ---------------------------------------------------------------------------


class TestEvidenceRelationships:
    def test_with_relationship_appends(self):
        ev = make_evidence()
        rel = EvidenceRelationship(
            from_evidence_id=ev.evidence_id,
            to_evidence_id="other-id",
            relationship_type=RelationshipType.SUPPORTS,
        )
        ev2 = ev.with_relationship(rel)
        assert len(ev2.relationships) == 1
        assert ev2.relationships[0].relationship_type == RelationshipType.SUPPORTS

    def test_with_relationship_immutability(self):
        ev = make_evidence()
        rel = EvidenceRelationship(
            from_evidence_id=ev.evidence_id,
            to_evidence_id="other-id",
            relationship_type=RelationshipType.CONTRADICTS,
        )
        ev.with_relationship(rel)
        assert len(ev.relationships) == 0  # original unchanged


# ---------------------------------------------------------------------------
# Serialisation
# ---------------------------------------------------------------------------


class TestEvidenceSerialization:
    def test_to_dict_contains_all_fields(self):
        ev = make_evidence(metrics={"sharpe": 1.0}, tags=("prod",))
        d = ev.to_dict()
        assert d["evidence_id"] == ev.evidence_id
        assert d["experiment_id"] == "exp-001"
        assert d["metrics"] == {"sharpe": 1.0}
        assert "prod" in d["tags"]
        assert "checksum" in d
        assert "environment" in d

    def test_to_dict_created_at_is_iso_string(self):
        ev = make_evidence()
        d = ev.to_dict()
        assert isinstance(d["created_at"], str)
        # Should parse back to a datetime
        parsed = datetime.fromisoformat(d["created_at"])
        assert parsed.tzinfo is not None

    def test_from_dict_roundtrip(self):
        ev = make_evidence(
            metrics={"sharpe": 1.42},
            tags=("tag1", "tag2"),
            notes="round trip",
            artifacts={"output": "/some/path"},
        )
        d = ev.to_dict()
        restored = Evidence.from_dict(d)
        assert restored.evidence_id == ev.evidence_id
        assert restored.metrics == ev.metrics
        assert set(restored.tags) == set(ev.tags)
        assert restored.notes == ev.notes
        assert restored.checksum == ev.checksum

    def test_from_dict_with_relationships(self):
        ev = make_evidence()
        rel = EvidenceRelationship(
            from_evidence_id=ev.evidence_id,
            to_evidence_id="other",
            relationship_type=RelationshipType.EXTENDS,
        )
        ev2 = ev.with_relationship(rel)
        restored = Evidence.from_dict(ev2.to_dict())
        assert len(restored.relationships) == 1
        assert restored.relationships[0].relationship_type == RelationshipType.EXTENDS

    def test_repr(self):
        ev = make_evidence()
        r = repr(ev)
        assert "Evidence(" in r
        assert ev.evidence_id in r

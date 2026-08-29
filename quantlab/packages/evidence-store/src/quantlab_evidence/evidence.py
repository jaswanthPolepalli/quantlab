"""
quantlab_evidence.evidence
===========================
Core Evidence domain model.

Evidence is the permanent, immutable record that an experiment was
performed and what it produced.  Every field that affects reproducibility
is captured at creation time.  Evidence may not be mutated; new versions
are created via :meth:`Evidence.new_version`.

Checksum
--------
A SHA-256 digest is computed over the canonical JSON representation of
all content fields (excluding the checksum itself and ``created_at``).
This guarantees tamper detection across filesystem moves or edits.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator

from quantlab_evidence.metadata import EnvironmentSnapshot
from quantlab_evidence.relationships import EvidenceRelationship


class Evidence(BaseModel):
    """Immutable research evidence record.

    Attributes
    ----------
    evidence_id:
        Globally unique identifier (UUID v4 string).
    experiment_id:
        ID of the experiment that produced this evidence.
    hypothesis_id:
        ID of the hypothesis being tested.
    created_at:
        UTC timestamp when the evidence was recorded.
    dataset_version:
        Pinned version of the dataset used.
    feature_versions:
        Mapping of feature-name → version string.
    configuration_version:
        Version identifier of the configuration snapshot.
    git_commit:
        Git commit hash of the codebase at recording time.
    parameters:
        Arbitrary key/value experiment parameters.
    metrics:
        Named numeric outcomes produced by the experiment.
    artifacts:
        Mapping of artifact-name → file-path or URI.
    notes:
        Free-form researcher notes.
    tags:
        Set of searchable labels applied to this evidence.
    relationships:
        Typed directed edges to other evidence records.
    environment:
        Runtime environment snapshot (for reproducibility).
    version:
        Monotonically increasing integer; 1 for the initial record,
        incremented by :meth:`new_version`.
    previous_version_id:
        ``evidence_id`` of the immediately preceding version (or ``None``
        for the root version).
    checksum:
        SHA-256 hex digest of the canonical content serialisation.
        Populated automatically by the model validator.
    """

    model_config = {"frozen": True}

    evidence_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    experiment_id: str = Field(min_length=1)
    hypothesis_id: str = Field(min_length=1)
    created_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    dataset_version: str = Field(min_length=1)
    feature_versions: dict[str, str] = Field(default_factory=dict)
    configuration_version: str = Field(min_length=1)
    git_commit: str = Field(min_length=1)
    parameters: dict[str, Any] = Field(default_factory=dict)
    metrics: dict[str, float] = Field(default_factory=dict)
    artifacts: dict[str, str] = Field(default_factory=dict)
    notes: str = ""
    tags: tuple[str, ...] = Field(default_factory=tuple)
    relationships: tuple[EvidenceRelationship, ...] = Field(default_factory=tuple)
    environment: EnvironmentSnapshot = Field(default_factory=EnvironmentSnapshot)
    version: int = Field(default=1, ge=1)
    previous_version_id: str | None = None
    checksum: str = Field(default="")

    # ------------------------------------------------------------------
    # Validators
    # ------------------------------------------------------------------

    @field_validator("created_at")
    @classmethod
    def _require_aware_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("created_at must be timezone-aware (UTC).")
        return value

    @model_validator(mode="after")
    def _compute_checksum(self) -> "Evidence":
        if not self.checksum:
            digest = _compute_checksum(self)
            # frozen model – use __dict__ bypass
            object.__setattr__(self, "checksum", digest)
        return self

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def verify_checksum(self) -> bool:
        """Return ``True`` when the stored checksum matches the computed digest."""
        return self.checksum == _compute_checksum(self)

    def new_version(
        self,
        *,
        notes: str | None = None,
        tags: list[str] | None = None,
        metrics: dict[str, float] | None = None,
        artifacts: dict[str, str] | None = None,
        parameters: dict[str, Any] | None = None,
        relationships: list[EvidenceRelationship] | None = None,
    ) -> "Evidence":
        """Return a new Evidence record that is the next version of this one.

        The previous record is unchanged (immutability preserved).
        The new record receives a fresh ``evidence_id``, incremented
        ``version``, and a backlink ``previous_version_id``.
        """
        return Evidence(
            experiment_id=self.experiment_id,
            hypothesis_id=self.hypothesis_id,
            dataset_version=self.dataset_version,
            feature_versions=dict(self.feature_versions),
            configuration_version=self.configuration_version,
            git_commit=self.git_commit,
            parameters={**self.parameters, **(parameters or {})},
            metrics={**self.metrics, **(metrics or {})},
            artifacts={**self.artifacts, **(artifacts or {})},
            notes=notes if notes is not None else self.notes,
            tags=tuple(tags) if tags is not None else self.tags,
            relationships=tuple(relationships) if relationships is not None else self.relationships,
            environment=self.environment,
            version=self.version + 1,
            previous_version_id=self.evidence_id,
        )

    def with_relationship(self, relationship: EvidenceRelationship) -> "Evidence":
        """Return a new Evidence with an additional relationship appended."""
        new_rels = self.relationships + (relationship,)
        # Build a temporary copy with blank checksum to compute the digest
        tmp = self.model_copy(update={"relationships": new_rels, "checksum": ""})
        digest = _compute_checksum(tmp)
        return self.model_copy(update={"relationships": new_rels, "checksum": digest})

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain, JSON-serialisable dictionary."""
        return {
            "evidence_id": self.evidence_id,
            "experiment_id": self.experiment_id,
            "hypothesis_id": self.hypothesis_id,
            "created_at": self.created_at.isoformat(),
            "dataset_version": self.dataset_version,
            "feature_versions": dict(self.feature_versions),
            "configuration_version": self.configuration_version,
            "git_commit": self.git_commit,
            "parameters": dict(self.parameters),
            "metrics": dict(self.metrics),
            "artifacts": dict(self.artifacts),
            "notes": self.notes,
            "tags": list(self.tags),
            "relationships": [r.to_dict() for r in self.relationships],
            "environment": self.environment.to_dict(),
            "version": self.version,
            "previous_version_id": self.previous_version_id,
            "checksum": self.checksum,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Evidence":
        """Deserialise from a plain dictionary (e.g. loaded from JSON on disk)."""
        from quantlab_evidence.relationships import EvidenceRelationship

        relationships = tuple(
            EvidenceRelationship.from_dict(r) for r in data.get("relationships", [])
        )
        environment = EnvironmentSnapshot.from_dict(data.get("environment", {}))

        return cls(
            evidence_id=data["evidence_id"],
            experiment_id=data["experiment_id"],
            hypothesis_id=data["hypothesis_id"],
            created_at=datetime.fromisoformat(data["created_at"]),
            dataset_version=data["dataset_version"],
            feature_versions=data.get("feature_versions", {}),
            configuration_version=data["configuration_version"],
            git_commit=data["git_commit"],
            parameters=data.get("parameters", {}),
            metrics=data.get("metrics", {}),
            artifacts=data.get("artifacts", {}),
            notes=data.get("notes", ""),
            tags=tuple(data.get("tags", [])),
            relationships=relationships,
            environment=environment,
            version=data.get("version", 1),
            previous_version_id=data.get("previous_version_id"),
            checksum=data.get("checksum", ""),
        )

    def __repr__(self) -> str:
        return (
            f"Evidence(evidence_id={self.evidence_id!r}, "
            f"experiment_id={self.experiment_id!r}, "
            f"version={self.version})"
        )


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _canonical_content(evidence: Evidence) -> dict[str, Any]:
    """Return the fields that form the checksum input (excludes checksum itself)."""
    return {
        "evidence_id": evidence.evidence_id,
        "experiment_id": evidence.experiment_id,
        "hypothesis_id": evidence.hypothesis_id,
        "dataset_version": evidence.dataset_version,
        "feature_versions": dict(sorted(evidence.feature_versions.items())),
        "configuration_version": evidence.configuration_version,
        "git_commit": evidence.git_commit,
        "parameters": evidence.parameters,
        "metrics": evidence.metrics,
        "artifacts": evidence.artifacts,
        "notes": evidence.notes,
        "tags": sorted(evidence.tags),
        "relationships": [r.to_dict() for r in evidence.relationships],
        "version": evidence.version,
        "previous_version_id": evidence.previous_version_id,
    }


def _compute_checksum(evidence: Evidence) -> str:
    """Compute the SHA-256 hex digest of the canonical evidence content."""
    payload = json.dumps(_canonical_content(evidence), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

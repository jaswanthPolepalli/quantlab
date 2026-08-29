"""
quantlab_evidence.query
========================
Declarative query / filter model for the Evidence Store.

A :class:`EvidenceQuery` is a value-object that describes filter criteria.
The :func:`matches` function evaluates a single :class:`Evidence` against a
query.  The store uses this to implement efficient, composable filtering
without any external query engine.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from quantlab_evidence.relationships import RelationshipType


class EvidenceQuery(BaseModel):
    """Declarative filter specification for evidence search.

    All fields are optional; omitting a field means *no constraint* on
    that dimension.  Multiple populated fields are combined with AND
    semantics.

    Attributes
    ----------
    experiment_id:
        Match evidence produced by this specific experiment.
    hypothesis_id:
        Match evidence associated with this hypothesis.
    tags:
        Evidence must carry **all** listed tags (AND logic).
    tags_any:
        Evidence must carry **at least one** listed tag (OR logic).
    created_after:
        Inclusive lower bound on ``created_at``.
    created_before:
        Exclusive upper bound on ``created_at``.
    dataset_version:
        Exact match on ``dataset_version``.
    feature_name:
        Evidence must include this feature key in ``feature_versions``.
    feature_version:
        If ``feature_name`` is set, the corresponding version must equal this.
    git_commit:
        Exact match on ``git_commit``.
    relationship_type:
        Evidence must have at least one relationship of this type.
    related_to:
        Evidence must have a relationship pointing to this ``evidence_id``.
    min_version:
        Evidence ``version`` must be >= this value.
    max_results:
        Cap the number of results returned (``0`` = unlimited).
    metadata:
        Arbitrary extra criteria carried through for custom search extensions.
    """

    model_config = {"frozen": True}

    experiment_id: str | None = None
    hypothesis_id: str | None = None
    tags: list[str] = Field(default_factory=list)
    tags_any: list[str] = Field(default_factory=list)
    created_after: datetime | None = None
    created_before: datetime | None = None
    dataset_version: str | None = None
    feature_name: str | None = None
    feature_version: str | None = None
    git_commit: str | None = None
    relationship_type: RelationshipType | None = None
    related_to: str | None = None
    min_version: int | None = None
    max_results: int = 0
    metadata: dict[str, Any] = Field(default_factory=dict)


def matches(evidence: Any, query: EvidenceQuery) -> bool:
    """Return ``True`` when *evidence* satisfies every constraint in *query*.

    Parameters
    ----------
    evidence:
        An :class:`~quantlab_evidence.evidence.Evidence` instance.
    query:
        The filter specification.
    """
    if query.experiment_id is not None and evidence.experiment_id != query.experiment_id:
        return False

    if query.hypothesis_id is not None and evidence.hypothesis_id != query.hypothesis_id:
        return False

    ev_tags = set(evidence.tags)
    if query.tags:
        if not all(t in ev_tags for t in query.tags):
            return False

    if query.tags_any:
        if not any(t in ev_tags for t in query.tags_any):
            return False

    if query.created_after is not None and evidence.created_at < query.created_after:
        return False

    if query.created_before is not None and evidence.created_at >= query.created_before:
        return False

    if query.dataset_version is not None and evidence.dataset_version != query.dataset_version:
        return False

    if query.feature_name is not None:
        if query.feature_name not in evidence.feature_versions:
            return False
        if (
            query.feature_version is not None
            and evidence.feature_versions[query.feature_name] != query.feature_version
        ):
            return False

    if query.git_commit is not None and evidence.git_commit != query.git_commit:
        return False

    if query.relationship_type is not None:
        rel_types = {r.relationship_type for r in evidence.relationships}
        if query.relationship_type not in rel_types:
            return False

    if query.related_to is not None:
        targets = {r.to_evidence_id for r in evidence.relationships}
        if query.related_to not in targets:
            return False

    if query.min_version is not None and evidence.version < query.min_version:
        return False

    return True

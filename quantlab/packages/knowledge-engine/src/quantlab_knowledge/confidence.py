"""
quantlab_knowledge.confidence
==============================
Immutable confidence history management.

Confidence is a float in [0.0, 1.0] that tracks how well-supported a
KnowledgeObject is by current evidence.  Every change is appended to an
append-only history list; the history is NEVER overwritten.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from quantlab_knowledge.exceptions import ConfidenceError


# ---------------------------------------------------------------------------
# ConfidenceEntry – a single immutable history entry
# ---------------------------------------------------------------------------


class ConfidenceEntry(BaseModel):
    """One immutable confidence observation."""

    model_config = {"frozen": True}

    value: float = Field(ge=0.0, le=1.0)
    reason: str
    evidence_id: str | None = None
    recorded_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))

    @field_validator("recorded_at")
    @classmethod
    def _require_tz(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            raise ValueError("recorded_at must be timezone-aware (UTC).")
        return v

    def to_dict(self) -> dict[str, Any]:
        return {
            "value": self.value,
            "reason": self.reason,
            "evidence_id": self.evidence_id,
            "recorded_at": self.recorded_at.isoformat(),
        }


# ---------------------------------------------------------------------------
# ConfidenceHistory – append-only series of ConfidenceEntry objects
# ---------------------------------------------------------------------------


class ConfidenceHistory(BaseModel):
    """Append-only confidence history for a single KnowledgeObject.

    Rules
    -----
    * History is *never* overwritten – only appended.
    * Confidence changes ONLY when new evidence arrives.
    * ``current_confidence`` reflects the most recent entry.
    """

    model_config = {"frozen": True}

    entries: tuple[ConfidenceEntry, ...] = Field(default_factory=tuple)

    @property
    def current_confidence(self) -> float:
        """Return the most recent confidence value, or 0.0 if empty."""
        if not self.entries:
            return 0.0
        return self.entries[-1].value

    def add_entry(
        self,
        value: float,
        reason: str,
        *,
        evidence_id: str | None = None,
        recorded_at: datetime | None = None,
    ) -> "ConfidenceHistory":
        """Return a new ConfidenceHistory with *value* appended.

        Parameters
        ----------
        value:
            New confidence in [0.0, 1.0].
        reason:
            Human-readable justification.
        evidence_id:
            Optional reference to the triggering evidence artefact.
        recorded_at:
            Override timestamp (defaults to UTC now).

        Raises
        ------
        ConfidenceError
            If *value* is outside [0.0, 1.0].
        """
        if not 0.0 <= value <= 1.0:
            raise ConfidenceError(f"confidence value must be in [0.0, 1.0], got {value!r}")
        entry = ConfidenceEntry(
            value=value,
            reason=reason,
            evidence_id=evidence_id,
            recorded_at=recorded_at or datetime.now(tz=UTC),
        )
        return ConfidenceHistory(entries=(*self.entries, entry))

    def to_list(self) -> list[dict[str, Any]]:
        """Serialise history as a list of plain dicts."""
        return [e.to_dict() for e in self.entries]

    def __len__(self) -> int:
        return len(self.entries)

    def __repr__(self) -> str:
        return (
            f"ConfidenceHistory(entries={len(self.entries)}, "
            f"current={self.current_confidence:.3f})"
        )

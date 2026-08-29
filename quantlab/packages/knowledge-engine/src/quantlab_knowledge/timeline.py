"""
quantlab_knowledge.timeline
============================
Chronological research timeline.

The timeline is an append-only ordered sequence of :class:`TimelineEvent`
entries.  Each entry captures a phase transition in the research lifecycle.

Research lifecycle order (informational; not enforced):
    ResearchQuestion → Experiment → Evidence → Validation → KnowledgeUpdate
"""

from __future__ import annotations

import json
import threading
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator

from quantlab_knowledge.exceptions import TimelineError


class TimelinePhase(StrEnum):
    """Named phase of the research lifecycle."""

    RESEARCH_QUESTION = "research_question"
    EXPERIMENT = "experiment"
    EVIDENCE = "evidence"
    VALIDATION = "validation"
    KNOWLEDGE_UPDATE = "knowledge_update"


class TimelineEvent(BaseModel):
    """An immutable entry in the research timeline."""

    model_config = {"frozen": True}

    event_id: str = Field(default_factory=lambda: __import__("uuid").uuid4().__str__())
    knowledge_id: str
    phase: TimelinePhase
    description: str
    artifact_id: str | None = None
    occurred_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("occurred_at")
    @classmethod
    def _require_tz(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            raise ValueError("occurred_at must be timezone-aware (UTC).")
        return v

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_id": self.event_id,
            "knowledge_id": self.knowledge_id,
            "phase": self.phase.value,
            "description": self.description,
            "artifact_id": self.artifact_id,
            "occurred_at": self.occurred_at.isoformat(),
            "metadata": self.metadata,
        }

    def __repr__(self) -> str:
        return (
            f"TimelineEvent(knowledge_id={self.knowledge_id!r}, "
            f"phase={self.phase.value!r}, occurred_at={self.occurred_at.isoformat()!r})"
        )


class ResearchTimeline:
    """Append-only ordered sequence of :class:`TimelineEvent` objects.

    All entries for a given knowledge_id are grouped internally for
    O(n_k) per-knowledge retrieval while overall insertion is O(1).

    Thread Safety
    -------------
    Safe for concurrent use via an internal ``threading.RLock``.
    """

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._events: list[TimelineEvent] = []
        # Index: knowledge_id -> list of positions in self._events
        self._by_knowledge: dict[str, list[int]] = {}

    def append(self, event: TimelineEvent) -> None:
        """Append *event* to the timeline.

        Raises
        ------
        TimelineError
            If *event* has a timestamp earlier than the most recent entry
            for the same knowledge_id (temporal ordering is enforced per-knowledge).
        """
        with self._lock:
            idx = len(self._events)
            knowledge_events = self._by_knowledge.get(event.knowledge_id, [])
            if knowledge_events:
                last_event = self._events[knowledge_events[-1]]
                if event.occurred_at < last_event.occurred_at:
                    raise TimelineError(
                        f"Timeline event for knowledge_id={event.knowledge_id!r} is earlier "
                        f"than the most recent entry "
                        f"({event.occurred_at.isoformat()} < {last_event.occurred_at.isoformat()})"
                    )
            self._events.append(event)
            if event.knowledge_id not in self._by_knowledge:
                self._by_knowledge[event.knowledge_id] = []
            self._by_knowledge[event.knowledge_id].append(idx)

    def events_for(self, knowledge_id: str) -> list[TimelineEvent]:
        """Return all timeline events for *knowledge_id* in chronological order."""
        with self._lock:
            indices = self._by_knowledge.get(knowledge_id, [])
            return [self._events[i] for i in indices]

    def events_in_range(
        self, start: datetime, end: datetime
    ) -> list[TimelineEvent]:
        """Return all events whose ``occurred_at`` falls within [start, end]."""
        with self._lock:
            return [e for e in self._events if start <= e.occurred_at <= end]

    def all_events(self) -> list[TimelineEvent]:
        """Return a snapshot of the full timeline in insertion order."""
        with self._lock:
            return list(self._events)

    def phases_for(self, knowledge_id: str) -> list[TimelinePhase]:
        """Return the sequence of phases recorded for *knowledge_id*."""
        return [e.phase for e in self.events_for(knowledge_id)]

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        with self._lock:
            return {"events": [e.to_dict() for e in self._events]}

    def save(self, path: Path) -> None:
        """Write timeline to *path* as JSON."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            data = self.to_dict()
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "ResearchTimeline":
        """Load a timeline from a previously saved JSON file.

        Raises
        ------
        TimelineError
            If the file is missing or cannot be parsed.
        """
        if not path.exists():
            raise TimelineError(f"Timeline file not found: {path}")
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise TimelineError(f"Timeline file is not valid JSON: {path}") from exc
        tl = cls()
        for ev_dict in data.get("events", []):
            tl.append(TimelineEvent(**ev_dict))
        return tl

    def __len__(self) -> int:
        with self._lock:
            return len(self._events)

    def __repr__(self) -> str:
        with self._lock:
            return f"ResearchTimeline(events={len(self._events)})"

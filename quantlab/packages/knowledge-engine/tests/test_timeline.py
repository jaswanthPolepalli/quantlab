"""Tests for quantlab_knowledge.timeline."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from quantlab_knowledge.exceptions import TimelineError
from quantlab_knowledge.timeline import (
    ResearchTimeline,
    TimelineEvent,
    TimelinePhase,
)


def make_event(
    knowledge_id: str = "kid-001",
    phase: TimelinePhase = TimelinePhase.RESEARCH_QUESTION,
    description: str = "test event",
    occurred_at: datetime | None = None,
) -> TimelineEvent:
    ts = occurred_at or datetime.now(tz=UTC)
    return TimelineEvent(
        knowledge_id=knowledge_id,
        phase=phase,
        description=description,
        occurred_at=ts,
    )


class TestTimelinePhase:
    def test_all_phases_exist(self):
        phases = {p.value for p in TimelinePhase}
        assert "research_question" in phases
        assert "experiment" in phases
        assert "evidence" in phases
        assert "validation" in phases
        assert "knowledge_update" in phases


class TestTimelineEvent:
    def test_construction(self):
        ev = make_event()
        assert ev.knowledge_id == "kid-001"
        assert ev.phase == TimelinePhase.RESEARCH_QUESTION

    def test_immutable(self):
        ev = make_event()
        with pytest.raises(Exception):
            ev.knowledge_id = "other"  # type: ignore[misc]

    def test_naive_timestamp_rejected(self):
        with pytest.raises(Exception):
            TimelineEvent(
                knowledge_id="k",
                phase=TimelinePhase.EVIDENCE,
                description="x",
                occurred_at=datetime(2024, 1, 1),
            )

    def test_artifact_id_optional(self):
        ev = TimelineEvent(
            knowledge_id="k",
            phase=TimelinePhase.EXPERIMENT,
            description="x",
            artifact_id="exp-001",
        )
        assert ev.artifact_id == "exp-001"

    def test_to_dict(self):
        ev = make_event()
        d = ev.to_dict()
        assert "knowledge_id" in d
        assert "phase" in d
        assert "description" in d
        assert "occurred_at" in d

    def test_repr(self):
        ev = make_event()
        assert "TimelineEvent" in repr(ev)


class TestResearchTimeline:
    def test_empty_timeline(self):
        tl = ResearchTimeline()
        assert len(tl) == 0

    def test_append_event(self):
        tl = ResearchTimeline()
        tl.append(make_event())
        assert len(tl) == 1

    def test_events_for_knowledge(self):
        tl = ResearchTimeline()
        tl.append(make_event("k1"))
        tl.append(make_event("k2"))
        tl.append(make_event("k1", TimelinePhase.EXPERIMENT))
        k1_events = tl.events_for("k1")
        assert len(k1_events) == 2

    def test_events_for_unknown_returns_empty(self):
        tl = ResearchTimeline()
        assert tl.events_for("no-such-id") == []

    def test_all_events(self):
        tl = ResearchTimeline()
        tl.append(make_event("k1"))
        tl.append(make_event("k2"))
        assert len(tl.all_events()) == 2

    def test_temporal_ordering_enforced(self):
        tl = ResearchTimeline()
        now = datetime.now(tz=UTC)
        tl.append(make_event("k1", occurred_at=now))
        with pytest.raises(TimelineError):
            tl.append(make_event("k1", occurred_at=now - timedelta(seconds=1)))

    def test_different_knowledge_ids_independent_ordering(self):
        tl = ResearchTimeline()
        now = datetime.now(tz=UTC)
        tl.append(make_event("k1", occurred_at=now))
        # k2 can have earlier time without error
        tl.append(make_event("k2", occurred_at=now - timedelta(hours=1)))
        assert len(tl) == 2

    def test_phases_for(self):
        tl = ResearchTimeline()
        tl.append(make_event("k1", TimelinePhase.RESEARCH_QUESTION))
        tl.append(make_event("k1", TimelinePhase.EXPERIMENT))
        phases = tl.phases_for("k1")
        assert phases == [TimelinePhase.RESEARCH_QUESTION, TimelinePhase.EXPERIMENT]

    def test_events_in_range(self):
        tl = ResearchTimeline()
        base = datetime(2024, 1, 1, tzinfo=UTC)
        tl.append(make_event("k1", occurred_at=base))
        tl.append(make_event("k1", occurred_at=base + timedelta(hours=1)))
        tl.append(make_event("k1", occurred_at=base + timedelta(hours=2)))
        in_range = tl.events_in_range(
            base, base + timedelta(hours=1)
        )
        assert len(in_range) == 2

    def test_repr(self):
        tl = ResearchTimeline()
        assert "ResearchTimeline" in repr(tl)


class TestTimelinePersistence:
    def test_save_and_load(self, tmp_path: Path):
        tl = ResearchTimeline()
        tl.append(make_event("k1", TimelinePhase.RESEARCH_QUESTION))
        tl.append(make_event("k1", TimelinePhase.EXPERIMENT))
        p = tmp_path / "timeline.json"
        tl.save(p)
        assert p.exists()
        tl2 = ResearchTimeline.load(p)
        assert len(tl2) == 2

    def test_load_missing_file(self, tmp_path: Path):
        with pytest.raises(TimelineError):
            ResearchTimeline.load(tmp_path / "no-such-file.json")

    def test_load_invalid_json(self, tmp_path: Path):
        p = tmp_path / "bad.json"
        p.write_text("not json", encoding="utf-8")
        with pytest.raises(TimelineError):
            ResearchTimeline.load(p)

    def test_to_dict(self):
        tl = ResearchTimeline()
        tl.append(make_event("k1"))
        d = tl.to_dict()
        assert "events" in d
        assert len(d["events"]) == 1

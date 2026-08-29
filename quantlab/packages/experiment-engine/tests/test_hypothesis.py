"""
Tests for quantlab_experiments.hypothesis.
"""

from __future__ import annotations

import pytest
from datetime import UTC, datetime

from quantlab_experiments.hypothesis import Hypothesis


class TestHypothesisCreation:
    def test_minimal_creation(self):
        h = Hypothesis(
            title="Min Hypothesis",
            description="Minimal test.",
            author="tester",
        )
        assert h.title == "Min Hypothesis"
        assert h.description == "Minimal test."
        assert h.author == "tester"
        assert isinstance(h.id, str)
        assert len(h.id) == 36  # UUID v4
        assert h.tags == ()
        assert h.assumptions == ()
        assert h.expected_outcomes == ()
        assert h.success_criteria == ()

    def test_full_creation(self):
        h = Hypothesis(
            title="Full Hypothesis",
            description="Comprehensive test.",
            author="researcher",
            tags=["alpha", "beta"],
            assumptions=["Markets are liquid."],
            expected_outcomes=["Positive alpha."],
            success_criteria=["Alpha > 2%"],
        )
        assert h.tags == ("alpha", "beta")
        assert h.assumptions == ("Markets are liquid.",)
        assert h.expected_outcomes == ("Positive alpha.",)
        assert h.success_criteria == ("Alpha > 2%",)

    def test_unique_ids(self):
        h1 = Hypothesis(title="H1", description="d", author="a")
        h2 = Hypothesis(title="H2", description="d", author="a")
        assert h1.id != h2.id

    def test_created_at_is_utc_aware(self):
        h = Hypothesis(title="T", description="d", author="a")
        assert h.created_at.tzinfo is not None

    def test_custom_created_at(self):
        ts = datetime(2025, 1, 1, tzinfo=UTC)
        h = Hypothesis(title="T", description="d", author="a", created_at=ts)
        assert h.created_at == ts

    def test_naive_timestamp_raises(self):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            Hypothesis(
                title="T",
                description="d",
                author="a",
                created_at=datetime(2025, 1, 1),  # naive
            )

    def test_immutable(self):
        h = Hypothesis(title="T", description="d", author="a")
        with pytest.raises(Exception):
            h.title = "Changed"  # type: ignore[misc]

    def test_title_min_length(self):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            Hypothesis(title="", description="d", author="a")

    def test_title_max_length(self):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            Hypothesis(title="x" * 201, description="d", author="a")

    def test_description_min_length(self):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            Hypothesis(title="T", description="", author="a")

    def test_author_min_length(self):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            Hypothesis(title="T", description="d", author="")

    def test_list_fields_coerced_to_tuple(self):
        h = Hypothesis(
            title="T",
            description="d",
            author="a",
            tags=["x", "y"],
            assumptions=["a1"],
            expected_outcomes=["o1"],
            success_criteria=["c1"],
        )
        assert isinstance(h.tags, tuple)
        assert isinstance(h.assumptions, tuple)
        assert isinstance(h.expected_outcomes, tuple)
        assert isinstance(h.success_criteria, tuple)

    def test_to_dict(self):
        h = Hypothesis(title="T", description="d", author="a", tags=["t1"])
        d = h.to_dict()
        assert d["title"] == "T"
        assert isinstance(d["tags"], list)
        assert isinstance(d["created_at"], str)

    def test_repr(self):
        h = Hypothesis(title="My Hypothesis", description="d", author="alice")
        assert "My Hypothesis" in repr(h)
        assert "alice" in repr(h)

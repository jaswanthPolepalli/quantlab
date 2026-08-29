"""Tests for kernel.events.priority."""

from __future__ import annotations

from kernel.events.priority import EventPriority


class TestEventPriority:
    def test_priority_values_are_ordered(self) -> None:
        assert EventPriority.CRITICAL > EventPriority.HIGH
        assert EventPriority.HIGH > EventPriority.NORMAL
        assert EventPriority.NORMAL > EventPriority.LOW
        assert EventPriority.LOW > EventPriority.MONITOR

    def test_is_int_enum(self) -> None:
        assert isinstance(EventPriority.NORMAL, int)
        assert int(EventPriority.NORMAL) == 500

    def test_specific_values(self) -> None:
        assert EventPriority.CRITICAL == 1000
        assert EventPriority.HIGH == 750
        assert EventPriority.NORMAL == 500
        assert EventPriority.LOW == 250
        assert EventPriority.MONITOR == 100

    def test_comparable_to_plain_int(self) -> None:
        assert EventPriority.NORMAL > 400
        assert EventPriority.NORMAL < 600
        assert EventPriority.CRITICAL >= 1000

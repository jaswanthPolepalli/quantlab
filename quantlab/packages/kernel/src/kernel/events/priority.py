"""
kernel.events.priority
======================
Event priority levels for the QuantLab kernel event framework.

Subscribers are dispatched in descending priority order.
Higher numeric value = higher priority = dispatched first.
"""

from __future__ import annotations

from enum import IntEnum


class EventPriority(IntEnum):
    """Standard priority levels for event subscribers.

    Dispatch order: CRITICAL → HIGH → NORMAL → LOW → MONITOR
    """

    CRITICAL = 1000
    HIGH = 750
    NORMAL = 500
    LOW = 250
    MONITOR = 100

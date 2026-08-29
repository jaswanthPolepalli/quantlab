"""
kernel.events.base
==================
Core event model for the QuantLab kernel event framework.

Every event carries strongly typed metadata plus an arbitrary payload.
Events are immutable after construction.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, Final

from pydantic import BaseModel, Field, field_validator, model_validator

# ---------------------------------------------------------------------------
# Event type constants
# ---------------------------------------------------------------------------


class EventCategory(StrEnum):
    """Top-level categories that classify every event in the framework."""

    DOMAIN = "domain"
    SYSTEM = "system"
    LIFECYCLE = "lifecycle"
    DIAGNOSTIC = "diagnostic"
    CUSTOM = "custom"


# ---------------------------------------------------------------------------
# Well-known event type prefixes (not exhaustive – consumers may extend)
# ---------------------------------------------------------------------------

DOMAIN_PREFIX: Final[str] = "domain."
SYSTEM_PREFIX: Final[str] = "system."
LIFECYCLE_PREFIX: Final[str] = "lifecycle."
DIAGNOSTIC_PREFIX: Final[str] = "diagnostic."
CUSTOM_PREFIX: Final[str] = "custom."


# ---------------------------------------------------------------------------
# Event model
# ---------------------------------------------------------------------------


class Event(BaseModel):
    """Immutable, strongly typed kernel event.

    All fields except *payload* and *metadata* are required.
    Timestamps are always UTC.

    Attributes
    ----------
    event_id:
        Globally unique identifier for this event instance (UUID v4).
    event_type:
        Dot-separated hierarchical type string, e.g. ``"system.startup"``.
        Must be non-empty and contain only alphanumeric characters, dots,
        hyphens, and underscores.
    timestamp:
        UTC datetime at which the event was created.  Defaults to *now*.
    source:
        Identifier of the component that produced this event.
    version:
        Schema version of the event.  Defaults to ``"1.0.0"``.
    correlation_id:
        Groups related events across a logical transaction or workflow.
        Defaults to a new UUID so every event belongs to *some* correlation.
    causation_id:
        ID of the event that caused this event, enabling causal chains.
        ``None`` for root events.
    metadata:
        Arbitrary key/value pairs that middleware and subscribers may use.
        Values must be JSON-serialisable scalars, lists, or dicts.
    payload:
        Domain-specific data.  The framework treats this as opaque.
        Middleware must NOT modify the payload.
    """

    model_config = {"frozen": True, "populate_by_name": True}

    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    source: str
    version: str = "1.0.0"
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    causation_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    payload: Any = None

    @field_validator("event_type")
    @classmethod
    def _validate_event_type(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("event_type must not be empty")
        # Allow alphanumeric, dots, hyphens, underscores, and wildcards (*)
        allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-_*")
        invalid = set(value) - allowed
        if invalid:
            raise ValueError(
                f"event_type contains invalid characters: {invalid!r}. "
                "Only alphanumeric, '.', '-', '_', and '*' are allowed."
            )
        return value

    @field_validator("source")
    @classmethod
    def _validate_source(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("source must not be empty")
        return value

    @model_validator(mode="after")
    def _ensure_utc_timestamp(self) -> Event:
        # Ensure timestamp is timezone-aware UTC (pydantic frozen model –
        # we cannot reassign; raise if caller passed a naive datetime).
        if self.timestamp.tzinfo is None:
            raise ValueError("timestamp must be timezone-aware (UTC recommended)")
        return self

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @property
    def category(self) -> str:
        """Return the top-level category inferred from the event_type prefix."""
        prefix = self.event_type.split(".")[0]
        try:
            return EventCategory(prefix).value
        except ValueError:
            return EventCategory.CUSTOM.value

    def with_metadata(self, **kwargs: Any) -> Event:
        """Return a new Event with additional metadata key/value pairs merged."""
        merged = {**self.metadata, **kwargs}
        return self.model_copy(update={"metadata": merged})

    def to_dict(self) -> dict[str, Any]:
        """Serialise the event to a plain dictionary."""
        data = self.model_dump()
        data["timestamp"] = self.timestamp.isoformat()
        return data

    def __repr__(self) -> str:
        return (
            f"Event(event_id={self.event_id!r}, event_type={self.event_type!r}, "
            f"source={self.source!r}, timestamp={self.timestamp.isoformat()!r})"
        )

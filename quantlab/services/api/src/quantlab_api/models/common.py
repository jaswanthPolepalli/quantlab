"""Common Pydantic response models shared across all routers."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, Field

DataT = TypeVar("DataT")


class ApiMeta(BaseModel):
    """Response metadata envelope."""

    timestamp: str = Field(
        default_factory=lambda: datetime.now(UTC).isoformat(),
        description="ISO-8601 UTC timestamp of the response.",
    )
    request_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique request identifier for tracing.",
    )
    version: str = Field(default="0.1.0", description="API version.")


class ApiError(BaseModel):
    """Structured error detail."""

    code: str = Field(..., description="Machine-readable error code.")
    message: str = Field(..., description="Human-readable error description.")
    details: dict[str, object] | None = Field(
        default=None, description="Optional additional error context."
    )


class ApiResponse(BaseModel, Generic[DataT]):
    """Standard API response envelope for all endpoints."""

    success: bool = Field(..., description="Whether the request succeeded.")
    data: DataT | None = Field(default=None, description="Response payload.")
    error: ApiError | None = Field(default=None, description="Error detail if failed.")
    meta: ApiMeta = Field(default_factory=ApiMeta, description="Response metadata.")

    @classmethod
    def ok(cls, data: DataT) -> ApiResponse[DataT]:
        """Create a successful response."""
        return cls(success=True, data=data)

    @classmethod
    def fail(cls, code: str, message: str) -> ApiResponse[None]:
        """Create a failure response."""
        return cls(success=False, error=ApiError(code=code, message=message))

"""Common Pydantic v2 base classes, pagination, and shared response envelopes."""

from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

T = TypeVar("T")


class TweetAPIModel(BaseModel):
    """Base model with camelCase alias mapping and forward-compatible extra fields."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        extra="allow",
    )


class Pagination(TweetAPIModel):
    """Cursor pagination metadata."""

    next_cursor: str | None = None
    prev_cursor: str | None = None


class RateLimitInfo(TweetAPIModel):
    """Rate-limit metadata parsed from response headers."""

    limit: int | None = None
    remaining: int | None = None
    reset: int | None = None
    retry_after: int | None = None
    timestamp: float | None = None


class DataResponse(TweetAPIModel, Generic[T]):
    """Generic envelope for ``{"data": ...}`` responses."""

    data: T


class PageResponse(TweetAPIModel, Generic[T]):
    """Generic envelope for cursor-paginated ``{"data": [...], "pagination": ...}`` responses."""

    data: list[T] = Field(default_factory=list)
    pagination: Pagination = Field(default_factory=Pagination)


class IdPageResponse(PageResponse[str]):
    """Paginated list of user IDs."""


class ActionData(TweetAPIModel):
    """Result payload for write/interaction actions."""

    id: str | None = None
    action: str | None = None
    timestamp: str | None = None
    success: bool = True
    message: str | None = None
    metadata: dict[str, Any] | None = None


class ActionResponse(DataResponse[ActionData]):
    """Envelope for write/interaction action responses."""


class FlexibleDataResponse(TweetAPIModel):
    """Open-schema response envelope for flexible analytics payloads."""

    data: Any = None


class NotificationPageResponse(PageResponse[dict[str, Any]]):
    """Paginated notifications response."""

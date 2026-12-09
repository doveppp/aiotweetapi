"""List models."""

from __future__ import annotations

from typing import Any

from .common import DataResponse, PageResponse, TweetAPIModel
from .user import User


class TwitterList(TweetAPIModel):
    """Twitter/X List details."""

    id: str
    name: str
    description: str | None = None
    mode: str | None = None
    owner: User | None = None
    banner_url: str | None = None
    default_banner_media: dict[str, Any] | None = None
    facepile_urls: list[str] | None = None
    member_count: int | None = None
    subscriber_count: int | None = None
    created_at: str | None = None
    slug: str | None = None
    uri: str | None = None


class ListResponse(DataResponse[TwitterList]):
    """Single list response."""


class ListPageResponse(PageResponse[TwitterList]):
    """Paginated lists response."""

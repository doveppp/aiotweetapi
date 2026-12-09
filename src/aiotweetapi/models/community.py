"""Community models."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from .common import DataResponse, PageResponse, TweetAPIModel
from .user import User


class Community(TweetAPIModel):
    """X Community details."""

    id: str
    name: str
    description: str | None = None
    banner_url: str | None = None
    avatar_url: str | None = None
    rules: list[dict[str, Any]] | None = None
    member_count: int | None = None
    moderator_count: int | None = None
    admin_count: int | None = None
    is_private: bool | None = None
    join_policy: str | None = None
    invites_policy: str | None = None
    join_question: str | None = None
    is_nsfw: bool | None = None
    creator: dict[str, Any] | None = None
    admin: dict[str, Any] | None = None
    topic: str | None = None
    search_tags: list[str] | None = None
    trending_hashtags: list[str] | None = None
    pinned_tweet_id: str | None = None
    created_at: str | None = None
    is_member: bool | None = None
    is_admin: bool | None = None
    is_moderator: bool | None = None
    can_post: bool | None = None
    is_banned: bool | None = None
    join_requests_enabled: bool | None = None


class CommunityMember(TweetAPIModel):
    """Community member entry."""

    user: User | None = None
    role: str
    joined_at: str | None = None
    invited_by: User | None = None
    permissions: list[str] | None = None
    contribution_stats: dict[str, Any] | None = None


class CommunitySearchResult(TweetAPIModel):
    """Summary entry returned by ``community.search``."""

    id: str
    name: str
    member_count: int | None = None
    topic: str | None = None
    is_nsfw: bool | None = None
    banner_url: str | None = None
    default_banner_url: str | None = None
    members_facepile: list[Any] | None = None


class CommunityResponse(DataResponse[Community]):
    """Single community response."""


class CommunityMemberPageResponse(PageResponse[CommunityMember]):
    """Paginated community members response."""


class CommunitySearchResponse(TweetAPIModel):
    """Community search response with top-level ``next_cursor``."""

    data: list[CommunitySearchResult] = Field(default_factory=list)
    next_cursor: str | None = None

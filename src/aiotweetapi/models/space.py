"""Spaces models."""

from __future__ import annotations

from typing import Any

from .common import DataResponse, TweetAPIModel
from .user import User


class Space(TweetAPIModel):
    """Twitter/X Space details."""

    id: str
    title: str | None = None
    state: str
    media_key: str | None = None
    created_at: int | None = None
    scheduled_start: int | None = None
    started_at: int | None = None
    ended_at: int | None = None
    updated_at: int | None = None
    creator: User | None = None
    total_live_listeners: int | None = None
    total_replay_watched: int | None = None
    participants: dict[str, Any] | None = None
    is_available_for_replay: bool | None = None
    is_available_for_clipping: bool | None = None
    content_type: str | None = None
    narrow_cast_space_type: int | None = None
    conversation_controls: int | None = None
    disallow_join: bool | None = None
    is_employee_only: bool | None = None
    is_locked: bool | None = None
    is_muted: bool | None = None
    no_incognito: bool | None = None
    max_guest_sessions: int | None = None
    max_admin_capacity: int | None = None
    topics: list[dict[str, Any]] | None = None
    tweet_id: str | None = None
    mentioned_user_ids: list[str] | None = None


class SpaceResponse(DataResponse[Space]):
    """Single Space response."""


class SpaceStreamData(TweetAPIModel):
    """Audio stream URL payload for a Space."""

    hls_url: str
    status: str
    stream_type: str
    share_url: str | None = None


class SpaceStreamResponse(DataResponse[SpaceStreamData]):
    """Space stream URL response."""

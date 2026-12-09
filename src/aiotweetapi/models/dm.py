"""Legacy unencrypted Direct Messages models."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from .common import TweetAPIModel


class DmSendResponse(TweetAPIModel):
    """Response for ``dm.send_dm``."""

    message: dict[str, Any] = Field(default_factory=dict)
    users: list[dict[str, Any]] = Field(default_factory=list)


class DmPermissionsResponse(TweetAPIModel):
    """Response for ``dm.get_dm_permissions``."""

    permissions: list[dict[str, Any]] = Field(default_factory=list)
    users: list[dict[str, Any]] = Field(default_factory=list)


class DmConversationResponse(TweetAPIModel):
    """Paginated conversation history for legacy DMs."""

    messages: list[dict[str, Any]] = Field(default_factory=list)
    users: list[dict[str, Any]] = Field(default_factory=list)
    conversation_info: dict[str, Any] = Field(default_factory=dict)
    cursor: str | None = None
    has_more: bool = False


class DmInboxResponse(TweetAPIModel):
    """Open-schema response for ``dm.get_inbox_initial_state``."""


class DmTimelineResponse(TweetAPIModel):
    """Open-schema response for trusted/untrusted DM inbox timelines."""

    cursor: str | None = None


class DmUpdatesResponse(TweetAPIModel):
    """Open-schema response for ``dm.get_dm_user_updates``."""

    cursor: str | None = None

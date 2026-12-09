"""XChat encrypted messaging models."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from .common import TweetAPIModel


class XChatSetupResponse(TweetAPIModel):
    """Response for ``xchat.setup``."""

    status: str
    user_id: str
    public_key_version: str
    message: str


class XChatConversationsResponse(TweetAPIModel):
    """Paginated XChat conversations list."""

    conversations: list[dict[str, Any]] = Field(default_factory=list)
    cursor: str | None = None
    graph_snapshot_id: str | None = None


class XChatSendResponse(TweetAPIModel):
    """Response for ``xchat.send``."""

    message_id: str
    conversation_id: str
    timestamp: int
    status: str
    recipient_id: str
    mode: str
    retried: bool | None = None


class XChatHistoryResponse(TweetAPIModel):
    """Paginated XChat message history."""

    messages: list[dict[str, Any]] = Field(default_factory=list)
    has_more: bool = False
    next_cursor: str | None = None


class XChatCanDmResponse(TweetAPIModel):
    """Response for ``xchat.can_dm``."""

    users: list[dict[str, Any]] = Field(default_factory=list)

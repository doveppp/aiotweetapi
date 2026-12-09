"""Structured request input models."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from .common import TweetAPIModel


class PollInput(TweetAPIModel):
    """Poll attachment options for post creation."""

    choices: list[str]
    duration_minutes: int


class ReplyOptionInput(TweetAPIModel):
    """Reply restriction settings."""

    mode: str
    regions: list[str] | None = None


class TweetMediaInput(TweetAPIModel):
    """Media reference attached to a tweet or community post."""

    media_id: str | None = Field(default=None, alias="media_id")
    url: str | None = None
    data: str | None = None
    type: str | None = None


class UploadMediaInput(TweetAPIModel):
    """Media payload for ``post.upload_media``."""

    url: str | None = None
    data: str | None = None
    type: str | None = None


class ProfileMediaInput(TweetAPIModel):
    """Avatar or banner image payload."""

    url: str | None = None
    data: str | None = None
    type: str | None = None


class DmMediaInput(TweetAPIModel):
    """Media attachment for legacy DM sending."""

    url: str | None = None
    data: str | None = None
    type: str | None = None


InputPayload = TweetAPIModel | dict[str, Any]

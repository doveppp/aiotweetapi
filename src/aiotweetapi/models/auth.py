"""Authentication models."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from .common import TweetAPIModel


class LoginData(TweetAPIModel):
    """Session cookies and user snapshot from ``auth.login``."""

    cookies: dict[str, str] = Field(default_factory=dict)
    user: dict[str, Any] = Field(default_factory=dict)
    timestamp: str | None = None


class LoginResponse(TweetAPIModel):
    """Response for ``auth.login``."""

    status: str
    data: LoginData

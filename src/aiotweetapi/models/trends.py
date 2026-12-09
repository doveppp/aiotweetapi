"""Trends models."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from .common import DataResponse, TweetAPIModel


class Trend(TweetAPIModel):
    """Trending topic."""

    name: str
    query: str
    url: str | None = None
    promoted: bool = False
    tweet_volume: int | None = None


class TrendLocation(TweetAPIModel):
    """Available location for trends lookup."""

    woeid: int
    name: str
    place_type: dict[str, Any]
    country: str | None = None
    country_code: str | None = None
    parent_id: int | None = None


class TrendsLocationSummary(TweetAPIModel):
    """Location summary embedded in ``TrendsData``."""

    woeid: int
    name: str


class TrendsData(TweetAPIModel):
    """Payload returned by ``GET /tw-v2/trends``."""

    location: TrendsLocationSummary
    as_of: str | None = None
    created_at: str | None = None
    trends: list[Trend] = Field(default_factory=list)


class TrendsResponse(DataResponse[TrendsData]):
    """Trends response envelope."""


class TrendLocationsResponse(DataResponse[list[TrendLocation]]):
    """Trend locations list response."""

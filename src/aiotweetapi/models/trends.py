"""Trends models."""

from __future__ import annotations

from typing import Any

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


class TrendsResponse(DataResponse[list[Trend]]):
    """Trends list response."""


class TrendLocationsResponse(DataResponse[list[TrendLocation]]):
    """Trend locations list response."""

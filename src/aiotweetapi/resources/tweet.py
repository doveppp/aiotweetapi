"""Tweet resource endpoints."""

from __future__ import annotations

from collections.abc import Sequence

from ..models.tweet import (
    RawTranslationResponse,
    TweetDetailsResponse,
    TweetLookupResponse,
    TweetPageResponse,
)
from ..models.user import UserPageResponse
from ._base import BaseResource, EndpointSpec, join_csv


class TweetResource(BaseResource):
    """Tweet details, lookup, engagement lists, and translation."""

    ENDPOINT_SPECS = (
        EndpointSpec("GET", "/tw-v2/tweet/details", ("tweetId",)),
        EndpointSpec("GET", "/tw-v2/tweet/details-by-ids", ("ids",)),
        EndpointSpec("GET", "/tw-v2/tweet/retweets", ("tweetId",)),
        EndpointSpec("GET", "/tw-v2/tweet/quotes", ("tweetId",)),
        EndpointSpec("GET", "/tw-v2/tweet/hidden-replies", ("tweetId",)),
        EndpointSpec("POST", "/tw-v2/tweet/translate"),
    )

    async def get_details_and_conversation(
        self,
        *,
        tweet_id: str,
        cursor: str | None = None,
        sort_by: str | None = None,
    ) -> TweetDetailsResponse:
        """Get tweet details, parent ancestors, and conversation replies."""
        raw = await self._client._get(
            "/tw-v2/tweet/details",
            {"tweetId": tweet_id, "cursor": cursor, "sortBy": sort_by},
        )
        return TweetDetailsResponse.model_validate(raw)

    async def get_details_by_ids(self, *, ids: str | Sequence[str]) -> TweetLookupResponse:
        """Batch-lookup tweets by IDs (comma-separated string or sequence)."""
        raw = await self._client._get("/tw-v2/tweet/details-by-ids", {"ids": join_csv(ids)})
        return TweetLookupResponse.model_validate(raw)

    async def get_retweets(
        self,
        *,
        tweet_id: str,
        cursor: str | None = None,
    ) -> UserPageResponse:
        """List users who retweeted a tweet."""
        raw = await self._client._get(
            "/tw-v2/tweet/retweets",
            {"tweetId": tweet_id, "cursor": cursor},
        )
        return UserPageResponse.model_validate(raw)

    async def get_quotes(
        self,
        *,
        tweet_id: str,
        cursor: str | None = None,
    ) -> TweetPageResponse:
        """List quote tweets for a tweet."""
        raw = await self._client._get(
            "/tw-v2/tweet/quotes",
            {"tweetId": tweet_id, "cursor": cursor},
        )
        return TweetPageResponse.model_validate(raw)

    async def get_hidden_replies(
        self,
        *,
        tweet_id: str,
        cursor: str | None = None,
    ) -> TweetPageResponse:
        """List hidden replies on a tweet."""
        raw = await self._client._get(
            "/tw-v2/tweet/hidden-replies",
            {"tweetId": tweet_id, "cursor": cursor},
        )
        return TweetPageResponse.model_validate(raw)

    async def translate(self, *, tweet_id: str, dst_lang: str) -> RawTranslationResponse:
        """Translate a tweet into ``dst_lang`` (read-only POST)."""
        raw = await self._client._post(
            "/tw-v2/tweet/translate",
            {"tweetId": tweet_id, "dstLang": dst_lang},
            read=True,
        )
        return RawTranslationResponse.model_validate(raw)

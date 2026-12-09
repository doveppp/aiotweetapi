"""Community resource endpoints."""

from __future__ import annotations

from collections.abc import Sequence

from ..models.common import ActionResponse
from ..models.community import (
    CommunityMemberPageResponse,
    CommunityResponse,
    CommunitySearchResponse,
)
from ..models.requests import InputPayload
from ..models.tweet import TweetPageResponse
from ._base import BaseResource, EndpointSpec, dump_input


class CommunityResource(BaseResource):
    """X Communities read, search, post, and membership operations."""

    ENDPOINT_SPECS = (
        EndpointSpec("GET", "/tw-v2/community/details", ("communityId",)),
        EndpointSpec("GET", "/tw-v2/community/tweets", ("communityId",)),
        EndpointSpec("GET", "/tw-v2/community/media", ("communityId",)),
        EndpointSpec("GET", "/tw-v2/community/members", ("communityId",)),
        EndpointSpec("GET", "/tw-v2/community/search", ("query",)),
        EndpointSpec("POST", "/tw-v2/interaction/create-community-post"),
        EndpointSpec("POST", "/tw-v2/interaction/create-community-post-with-media"),
        EndpointSpec("POST", "/tw-v2/interaction/reply-community-post"),
        EndpointSpec("POST", "/tw-v2/interaction/reply-community-post-with-media"),
        EndpointSpec("POST", "/tw-v2/interaction/create-community-quote"),
        EndpointSpec("POST", "/tw-v2/interaction/create-community-quote-with-media"),
        EndpointSpec("POST", "/tw-v2/interaction/join-community"),
        EndpointSpec("POST", "/tw-v2/interaction/leave-community"),
    )

    async def get_details(self, *, community_id: str) -> CommunityResponse:
        raw = await self._client._get("/tw-v2/community/details", {"communityId": community_id})
        return CommunityResponse.model_validate(raw)

    async def get_tweets(
        self,
        *,
        community_id: str,
        cursor: str | None = None,
        sort_by: str | None = None,
    ) -> TweetPageResponse:
        raw = await self._client._get(
            "/tw-v2/community/tweets",
            {"communityId": community_id, "cursor": cursor, "sortBy": sort_by},
        )
        return TweetPageResponse.model_validate(raw)

    async def get_media(
        self,
        *,
        community_id: str,
        cursor: str | None = None,
    ) -> TweetPageResponse:
        raw = await self._client._get(
            "/tw-v2/community/media",
            {"communityId": community_id, "cursor": cursor},
        )
        return TweetPageResponse.model_validate(raw)

    async def get_members(
        self,
        *,
        community_id: str,
        cursor: str | None = None,
    ) -> CommunityMemberPageResponse:
        raw = await self._client._get(
            "/tw-v2/community/members",
            {"communityId": community_id, "cursor": cursor},
        )
        return CommunityMemberPageResponse.model_validate(raw)

    async def search(
        self,
        *,
        query: str,
        cursor: str | None = None,
    ) -> CommunitySearchResponse:
        raw = await self._client._get(
            "/tw-v2/community/search",
            {"query": query, "cursor": cursor},
        )
        return CommunitySearchResponse.model_validate(raw)

    async def create_post(
        self,
        *,
        auth_token: str,
        text: str,
        community_id: str,
        proxy: str,
        disable_link_preview: bool | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/create-community-post",
            {
                "authToken": auth_token,
                "text": text,
                "communityId": community_id,
                "proxy": proxy,
                "disableLinkPreview": disable_link_preview,
            },
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def create_post_with_media(
        self,
        *,
        auth_token: str,
        text: str,
        community_id: str,
        media: Sequence[InputPayload],
        proxy: str,
        disable_link_preview: bool | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/create-community-post-with-media",
            {
                "authToken": auth_token,
                "text": text,
                "communityId": community_id,
                "media": [dump_input(m) for m in media],
                "proxy": proxy,
                "disableLinkPreview": disable_link_preview,
            },
            read=False,
            upload=True,
        )
        return ActionResponse.model_validate(raw)

    async def reply_post(
        self,
        *,
        auth_token: str,
        text: str,
        tweet_id: str,
        community_id: str,
        proxy: str,
        disable_link_preview: bool | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/reply-community-post",
            {
                "authToken": auth_token,
                "text": text,
                "tweetId": tweet_id,
                "communityId": community_id,
                "proxy": proxy,
                "disableLinkPreview": disable_link_preview,
            },
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def reply_post_with_media(
        self,
        *,
        auth_token: str,
        text: str,
        tweet_id: str,
        community_id: str,
        media: Sequence[InputPayload],
        proxy: str,
        disable_link_preview: bool | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/reply-community-post-with-media",
            {
                "authToken": auth_token,
                "text": text,
                "tweetId": tweet_id,
                "communityId": community_id,
                "media": [dump_input(m) for m in media],
                "proxy": proxy,
                "disableLinkPreview": disable_link_preview,
            },
            read=False,
            upload=True,
        )
        return ActionResponse.model_validate(raw)

    async def create_quote(
        self,
        *,
        auth_token: str,
        text: str,
        attachment_url: str,
        community_id: str,
        proxy: str,
        disable_link_preview: bool | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/create-community-quote",
            {
                "authToken": auth_token,
                "text": text,
                "attachmentUrl": attachment_url,
                "communityId": community_id,
                "proxy": proxy,
                "disableLinkPreview": disable_link_preview,
            },
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def create_quote_with_media(
        self,
        *,
        auth_token: str,
        text: str,
        attachment_url: str,
        community_id: str,
        media: Sequence[InputPayload],
        proxy: str,
        disable_link_preview: bool | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/create-community-quote-with-media",
            {
                "authToken": auth_token,
                "text": text,
                "attachmentUrl": attachment_url,
                "communityId": community_id,
                "media": [dump_input(m) for m in media],
                "proxy": proxy,
                "disableLinkPreview": disable_link_preview,
            },
            read=False,
            upload=True,
        )
        return ActionResponse.model_validate(raw)

    async def join(
        self,
        *,
        auth_token: str,
        community_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/join-community",
            {"authToken": auth_token, "communityId": community_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def leave(
        self,
        *,
        auth_token: str,
        community_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/leave-community",
            {"authToken": auth_token, "communityId": community_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

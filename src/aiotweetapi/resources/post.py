"""Post creation, media upload, and tweet management resource endpoints."""

from __future__ import annotations

from collections.abc import Sequence

from ..models.common import ActionResponse
from ..models.requests import InputPayload
from ..models.tweet import MediaStatusResponse, UploadMediaResponse
from ._base import BaseResource, EndpointSpec, dump_input


class PostResource(BaseResource):
    """Create, reply, quote, delete, pin, hide replies, and upload media."""

    ENDPOINT_SPECS = (
        EndpointSpec("POST", "/tw-v2/interaction/create-post"),
        EndpointSpec("POST", "/tw-v2/interaction/create-post-quote"),
        EndpointSpec("POST", "/tw-v2/interaction/create-post-with-media"),
        EndpointSpec("POST", "/tw-v2/interaction/upload-media"),
        EndpointSpec("GET", "/tw-v2/interaction/media-status", ("authToken", "proxy", "mediaId")),
        EndpointSpec("POST", "/tw-v2/interaction/reply-post"),
        EndpointSpec("POST", "/tw-v2/interaction/reply-post-with-media"),
        EndpointSpec("POST", "/tw-v2/interaction/delete-post"),
        EndpointSpec("POST", "/tw-v2/interaction/pin-post"),
        EndpointSpec("POST", "/tw-v2/interaction/unpin-post"),
        EndpointSpec("POST", "/tw-v2/interaction/hide-reply"),
        EndpointSpec("POST", "/tw-v2/interaction/unhide-reply"),
    )

    async def create_post(
        self,
        *,
        auth_token: str,
        text: str,
        proxy: str,
        disable_link_preview: bool | None = None,
        reply_option: InputPayload | None = None,
        poll: InputPayload | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/create-post",
            {
                "authToken": auth_token,
                "text": text,
                "proxy": proxy,
                "disableLinkPreview": disable_link_preview,
                "replyOption": dump_input(reply_option),
                "poll": dump_input(poll),
            },
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def create_post_quote(
        self,
        *,
        auth_token: str,
        text: str,
        attachment_url: str,
        proxy: str,
        disable_link_preview: bool | None = None,
        reply_option: InputPayload | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/create-post-quote",
            {
                "authToken": auth_token,
                "text": text,
                "attachmentUrl": attachment_url,
                "proxy": proxy,
                "disableLinkPreview": disable_link_preview,
                "replyOption": dump_input(reply_option),
            },
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def create_post_with_media(
        self,
        *,
        auth_token: str,
        text: str,
        media: Sequence[InputPayload],
        proxy: str,
        disable_link_preview: bool | None = None,
        reply_option: InputPayload | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/create-post-with-media",
            {
                "authToken": auth_token,
                "text": text,
                "media": [dump_input(m) for m in media],
                "proxy": proxy,
                "disableLinkPreview": disable_link_preview,
                "replyOption": dump_input(reply_option),
            },
            read=False,
            upload=True,
        )
        return ActionResponse.model_validate(raw)

    async def upload_media(
        self,
        *,
        auth_token: str,
        proxy: str,
        media: InputPayload,
    ) -> UploadMediaResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/upload-media",
            {
                "authToken": auth_token,
                "proxy": proxy,
                "media": dump_input(media),
            },
            read=False,
            upload=True,
        )
        return UploadMediaResponse.model_validate(raw)

    async def get_media_status(
        self,
        *,
        auth_token: str,
        proxy: str,
        media_id: str,
    ) -> MediaStatusResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/media-status",
            {"authToken": auth_token, "proxy": proxy, "mediaId": media_id},
        )
        return MediaStatusResponse.model_validate(raw)

    async def reply_post(
        self,
        *,
        auth_token: str,
        text: str,
        tweet_id: str,
        proxy: str,
        disable_link_preview: bool | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/reply-post",
            {
                "authToken": auth_token,
                "text": text,
                "tweetId": tweet_id,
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
        media: Sequence[InputPayload],
        proxy: str,
        disable_link_preview: bool | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/reply-post-with-media",
            {
                "authToken": auth_token,
                "text": text,
                "tweetId": tweet_id,
                "media": [dump_input(m) for m in media],
                "proxy": proxy,
                "disableLinkPreview": disable_link_preview,
            },
            read=False,
            upload=True,
        )
        return ActionResponse.model_validate(raw)

    async def delete_post(
        self,
        *,
        auth_token: str,
        tweet_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/delete-post",
            {"authToken": auth_token, "tweetId": tweet_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def pin_post(
        self,
        *,
        auth_token: str,
        tweet_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/pin-post",
            {"authToken": auth_token, "tweetId": tweet_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def unpin_post(
        self,
        *,
        auth_token: str,
        tweet_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/unpin-post",
            {"authToken": auth_token, "tweetId": tweet_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def hide_reply(
        self,
        *,
        auth_token: str,
        tweet_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/hide-reply",
            {"authToken": auth_token, "tweetId": tweet_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def unhide_reply(
        self,
        *,
        auth_token: str,
        tweet_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/unhide-reply",
            {"authToken": auth_token, "tweetId": tweet_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

"""Legacy unencrypted Direct Messages resource endpoints."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from ..models.common import ActionResponse
from ..models.dm import (
    DmConversationResponse,
    DmInboxResponse,
    DmPermissionsResponse,
    DmSendResponse,
    DmTimelineResponse,
    DmUpdatesResponse,
)
from ..models.requests import InputPayload
from ._base import BaseResource, EndpointSpec, dump_input, join_csv


class UnencryptedDMResource(BaseResource):
    """Legacy Direct Messages operations."""

    ENDPOINT_SPECS = (
        EndpointSpec("POST", "/tw-v2/interaction/send-dm"),
        EndpointSpec("GET", "/tw-v2/interaction/dm-permissions", ("authToken", "recipientIds")),
        EndpointSpec("GET", "/tw-v2/interaction/inbox-initial-state", ("authToken",)),
        EndpointSpec("GET", "/tw-v2/interaction/inbox-timeline-trusted", ("authToken", "cursor")),
        EndpointSpec("GET", "/tw-v2/interaction/inbox-timeline-untrusted", ("authToken", "cursor")),
        EndpointSpec("GET", "/tw-v2/interaction/conversation", ("authToken", "conversationId")),
        EndpointSpec("GET", "/tw-v2/interaction/dm-user-updates", ("authToken", "cursor")),
        EndpointSpec("POST", "/tw-v2/interaction/accept-conversation"),
    )

    async def send_dm(
        self,
        *,
        auth_token: str,
        conversation_id: str,
        text: str,
        proxy: str,
        request_id: str | None = None,
        media: InputPayload | Sequence[InputPayload] | None = None,
    ) -> DmSendResponse:
        media_payload: list[dict[str, Any] | None] | None = None
        if media is not None:
            if isinstance(media, Sequence) and not isinstance(media, (str, bytes)):
                media_payload = [dump_input(m) for m in media]
            else:
                media_payload = [dump_input(media)]

        raw = await self._client._post(
            "/tw-v2/interaction/send-dm",
            {
                "authToken": auth_token,
                "conversationId": conversation_id,
                "text": text,
                "proxy": proxy,
                "requestId": request_id,
                "media": media_payload,
            },
            read=False,
            upload=media is not None,
        )
        return DmSendResponse.model_validate(raw)

    async def get_dm_permissions(
        self,
        *,
        auth_token: str,
        recipient_ids: str | Sequence[str],
        proxy: str | None = None,
    ) -> DmPermissionsResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/dm-permissions",
            {"authToken": auth_token, "recipientIds": join_csv(recipient_ids), "proxy": proxy},
        )
        return DmPermissionsResponse.model_validate(raw)

    async def get_inbox_initial_state(
        self,
        *,
        auth_token: str,
        proxy: str | None = None,
    ) -> DmInboxResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/inbox-initial-state",
            {"authToken": auth_token, "proxy": proxy},
        )
        return DmInboxResponse.model_validate(raw)

    async def get_inbox_trusted(
        self,
        *,
        auth_token: str,
        cursor: str,
        filter_low_quality: bool | None = None,
        proxy: str | None = None,
    ) -> DmTimelineResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/inbox-timeline-trusted",
            {
                "authToken": auth_token,
                "cursor": cursor,
                "filterLowQuality": filter_low_quality,
                "proxy": proxy,
            },
        )
        return DmTimelineResponse.model_validate(raw)

    async def get_inbox_untrusted(
        self,
        *,
        auth_token: str,
        cursor: str,
        filter_low_quality: bool | None = None,
        proxy: str | None = None,
    ) -> DmTimelineResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/inbox-timeline-untrusted",
            {
                "authToken": auth_token,
                "cursor": cursor,
                "filterLowQuality": filter_low_quality,
                "proxy": proxy,
            },
        )
        return DmTimelineResponse.model_validate(raw)

    async def get_conversation(
        self,
        *,
        auth_token: str,
        conversation_id: str,
        cursor: str | None = None,
        proxy: str | None = None,
    ) -> DmConversationResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/conversation",
            {
                "authToken": auth_token,
                "conversationId": conversation_id,
                "cursor": cursor,
                "proxy": proxy,
            },
        )
        return DmConversationResponse.model_validate(raw)

    async def get_dm_user_updates(
        self,
        *,
        auth_token: str,
        cursor: str,
        proxy: str | None = None,
    ) -> DmUpdatesResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/dm-user-updates",
            {"authToken": auth_token, "cursor": cursor, "proxy": proxy},
        )
        return DmUpdatesResponse.model_validate(raw)

    async def accept_conversation(
        self,
        *,
        auth_token: str,
        conversation_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/accept-conversation",
            {"authToken": auth_token, "conversationId": conversation_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

"""XChat encrypted messaging resource endpoints."""

from __future__ import annotations

from collections.abc import Sequence

from ..models.xchat import (
    XChatCanDmResponse,
    XChatConversationsResponse,
    XChatHistoryResponse,
    XChatSendResponse,
    XChatSetupResponse,
)
from ._base import BaseResource, EndpointSpec


class XChatResource(BaseResource):
    """Encrypted XChat setup, conversations, history, and messaging."""

    ENDPOINT_SPECS = (
        EndpointSpec("POST", "/tw-v2/xchat/setup"),
        EndpointSpec("POST", "/tw-v2/xchat/conversations"),
        EndpointSpec("POST", "/tw-v2/xchat/send"),
        EndpointSpec("POST", "/tw-v2/xchat/history"),
        EndpointSpec("POST", "/tw-v2/xchat/can-dm"),
    )

    async def setup(
        self,
        *,
        auth_token: str,
        user_id: str,
        pin: str,
        proxy: str | None = None,
    ) -> XChatSetupResponse:
        raw = await self._client._post(
            "/tw-v2/xchat/setup",
            {"authToken": auth_token, "userId": user_id, "pin": pin, "proxy": proxy},
            read=False,
        )
        return XChatSetupResponse.model_validate(raw)

    async def get_conversations(
        self,
        *,
        auth_token: str,
        cursor: str | None = None,
        graph_snapshot_id: str | None = None,
        limit: int | None = None,
        proxy: str | None = None,
    ) -> XChatConversationsResponse:
        raw = await self._client._post(
            "/tw-v2/xchat/conversations",
            {
                "authToken": auth_token,
                "cursor": cursor,
                "graphSnapshotId": graph_snapshot_id,
                "limit": limit,
                "proxy": proxy,
            },
            read=True,
        )
        return XChatConversationsResponse.model_validate(raw)

    async def send(
        self,
        *,
        auth_token: str,
        recipient_id: str,
        message: str,
        conversation_token: str | None = None,
        conversation_key_version: str | None = None,
        encrypted_conversation_key: str | None = None,
        proxy: str | None = None,
    ) -> XChatSendResponse:
        raw = await self._client._post(
            "/tw-v2/xchat/send",
            {
                "authToken": auth_token,
                "recipientId": recipient_id,
                "message": message,
                "conversationToken": conversation_token,
                "conversationKeyVersion": conversation_key_version,
                "encryptedConversationKey": encrypted_conversation_key,
                "proxy": proxy,
            },
            read=False,
        )
        return XChatSendResponse.model_validate(raw)

    async def get_history(
        self,
        *,
        auth_token: str,
        conversation_id: str,
        cursor: str | None = None,
        limit: int | None = None,
        proxy: str | None = None,
    ) -> XChatHistoryResponse:
        raw = await self._client._post(
            "/tw-v2/xchat/history",
            {
                "authToken": auth_token,
                "conversationId": conversation_id,
                "cursor": cursor,
                "limit": limit,
                "proxy": proxy,
            },
            read=True,
        )
        return XChatHistoryResponse.model_validate(raw)

    async def can_dm(
        self,
        *,
        auth_token: str,
        user_ids: Sequence[str],
        proxy: str | None = None,
    ) -> XChatCanDmResponse:
        raw = await self._client._post(
            "/tw-v2/xchat/can-dm",
            {"authToken": auth_token, "userIds": list(user_ids), "proxy": proxy},
            read=True,
        )
        return XChatCanDmResponse.model_validate(raw)

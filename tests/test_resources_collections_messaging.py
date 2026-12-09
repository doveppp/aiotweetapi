from __future__ import annotations

import json
from typing import Any

import httpx2

from aiotweetapi.client import AsyncTweetAPI
from aiotweetapi.models import DmMediaInput, TweetMediaInput
from aiotweetapi.resources.community import CommunityResource
from aiotweetapi.resources.dm import UnencryptedDMResource
from aiotweetapi.resources.list_ import ListResource
from aiotweetapi.resources.xchat import XChatResource


async def test_list_and_community_resources() -> None:
    recorded: list[tuple[str, str, Any, float | None]] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        body = json.loads(request.content.decode()) if request.content else None
        timeout_ext = request.extensions.get("timeout", {})
        read_to = timeout_ext.get("read") if isinstance(timeout_ext, dict) else None
        recorded.append((request.method, request.url.path, body, read_to))
        path = request.url.path
        if path in {"/tw-v2/list/details", "/tw-v2/list/create"}:
            return httpx2.Response(200, json={"data": {"id": "l1", "name": "Dev"}})
        if path == "/tw-v2/community/details":
            return httpx2.Response(200, json={"data": {"id": "c1", "name": "Python"}})
        if path == "/tw-v2/community/search":
            return httpx2.Response(
                200, json={"data": [{"id": "c1", "name": "Python"}], "nextCursor": None}
            )
        if path == "/tw-v2/community/members":
            return httpx2.Response(
                200,
                json={
                    "data": [{"user": {"id": "1", "username": "u"}, "role": "member"}],
                    "pagination": {"nextCursor": None, "prevCursor": None},
                },
            )
        if request.method == "GET":
            return httpx2.Response(
                200, json={"data": [], "pagination": {"nextCursor": None, "prevCursor": None}}
            )
        return httpx2.Response(200, json={"data": {"id": "1", "action": "ok", "success": True}})

    async with AsyncTweetAPI(
        "test-key",
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(handler)),
    ) as client:
        lst = ListResource(client)
        comm = CommunityResource(client)

        l_det = await lst.get_details(list_id="l1")
        assert l_det.data.name == "Dev"
        await lst.create(auth_token="tok", name="Dev")
        await lst.add_member(auth_token="tok", list_id="l1", user_id="u1")

        c_det = await comm.get_details(community_id="c1")
        assert c_det.data.name == "Python"
        c_search = await comm.search(query="python")
        assert c_search.data[0].id == "c1"
        c_mem = await comm.get_members(community_id="c1")
        assert c_mem.data[0].role == "member"
        await comm.create_post_with_media(
            auth_token="tok",
            text="hi",
            community_id="c1",
            media=[TweetMediaInput(media_id="m1")],
            proxy="http://p:8080",
        )
        await comm.join(auth_token="tok", community_id="c1")

    assert recorded[6][1] == "/tw-v2/interaction/create-community-post-with-media"
    assert recorded[6][3] == 120.0


async def test_dm_and_xchat_resources() -> None:
    recorded: list[tuple[str, str, dict[str, str], Any, float | None]] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        body = json.loads(request.content.decode()) if request.content else None
        timeout_ext = request.extensions.get("timeout", {})
        read_to = timeout_ext.get("read") if isinstance(timeout_ext, dict) else None
        recorded.append((request.method, request.url.path, dict(request.url.params), body, read_to))
        path = request.url.path
        if path == "/tw-v2/interaction/send-dm":
            return httpx2.Response(200, json={"message": {"id": "m1"}, "users": []})
        if path == "/tw-v2/interaction/dm-permissions":
            return httpx2.Response(200, json={"permissions": [], "users": []})
        if path == "/tw-v2/interaction/conversation":
            return httpx2.Response(
                200, json={"messages": [], "users": [], "conversationInfo": {}, "hasMore": False}
            )
        if path == "/tw-v2/xchat/setup":
            return httpx2.Response(
                200,
                json={"status": "ok", "userId": "1", "publicKeyVersion": "v1", "message": "done"},
            )
        if path == "/tw-v2/xchat/conversations":
            return httpx2.Response(200, json={"conversations": [], "cursor": None})
        if path == "/tw-v2/xchat/send":
            return httpx2.Response(
                200,
                json={
                    "messageId": "xm1",
                    "conversationId": "xc1",
                    "timestamp": 1700000000,
                    "status": "sent",
                    "recipientId": "2",
                    "mode": "e2ee",
                },
            )
        if path == "/tw-v2/xchat/history":
            return httpx2.Response(200, json={"messages": [], "hasMore": False, "nextCursor": None})
        if path == "/tw-v2/xchat/can-dm":
            return httpx2.Response(200, json={"users": [{"userId": "2", "canDm": True}]})
        return httpx2.Response(200, json={})

    async with AsyncTweetAPI(
        "test-key",
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(handler)),
    ) as client:
        dm = UnencryptedDMResource(client)
        xchat = XChatResource(client)

        await dm.get_dm_permissions(auth_token="tok", recipient_ids=["1", "2"])
        await dm.send_dm(
            auth_token="tok",
            conversation_id="c1",
            text="hi",
            proxy="http://p:8080",
        )
        await dm.send_dm(
            auth_token="tok",
            conversation_id="c1",
            text="pic",
            proxy="http://p:8080",
            media=DmMediaInput(url="https://example.com/a.jpg", type="image/jpeg"),
        )
        conv = await dm.get_conversation(auth_token="tok", conversation_id="c1")
        assert conv.has_more is False

        can = await xchat.can_dm(auth_token="tok", user_ids=["2", "3"])
        assert can.users[0]["canDm"] is True
        sent = await xchat.send(auth_token="tok", recipient_id="2", message="secret")
        assert sent.message_id == "xm1"

    assert recorded[0][2]["recipientIds"] == "1,2"
    assert recorded[1][4] == 30.0
    assert recorded[2][4] == 120.0
    assert recorded[2][3]["media"] == [{"url": "https://example.com/a.jpg", "type": "image/jpeg"}]
    assert recorded[4][3]["userIds"] == ["2", "3"]

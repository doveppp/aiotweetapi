from __future__ import annotations

import json
from typing import Any

import httpx2
import pytest

from aiotweetapi.client import AsyncTweetAPI
from aiotweetapi.errors import ServerError
from aiotweetapi.models import (
    PollInput,
    ProfileMediaInput,
    ReplyOptionInput,
    TweetMediaInput,
    UploadMediaInput,
)
from aiotweetapi.resources.auth import AuthResource
from aiotweetapi.resources.interaction import InteractionResource
from aiotweetapi.resources.post import PostResource
from aiotweetapi.resources.profile import ProfileResource


async def test_post_profile_auth_and_interaction_write() -> None:
    recorded: list[tuple[str, str, Any, float | None]] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        body = json.loads(request.content.decode()) if request.content else None
        timeout_ext = request.extensions.get("timeout", {})
        read_to = timeout_ext.get("read") if isinstance(timeout_ext, dict) else None
        recorded.append((request.method, request.url.path, body, read_to))
        path = request.url.path
        if path == "/tw-v2/interaction/upload-media":
            return httpx2.Response(200, json={"data": {"mediaId": "99", "type": "image"}})
        if path == "/tw-v2/interaction/media-status":
            return httpx2.Response(200, json={"data": {"mediaId": "99", "state": "succeeded"}})
        if path in {
            "/tw-v2/profile/update",
            "/tw-v2/profile/avatar",
            "/tw-v2/profile/banner",
            "/tw-v2/profile/remove-banner",
        }:
            return httpx2.Response(200, json={"data": {"id": "1", "username": "me"}})
        if path == "/tw-v2/profile/username":
            return httpx2.Response(200, json={"data": {"username": "new_name"}})
        if path == "/tw-v2/profile/privacy":
            return httpx2.Response(200, json={"data": {"isPrivate": True}})
        if path == "/tw-v2/auth/login":
            return httpx2.Response(
                200,
                json={
                    "status": "success",
                    "data": {"cookies": {"auth_token": "tok"}, "user": {"id": "1"}},
                },
            )
        if path == "/tw-v2/interaction/user-analytics":
            return httpx2.Response(200, json={"data": {"impressions": 42}})
        if path in {
            "/tw-v2/interaction/bookmarks",
            "/tw-v2/interaction/likes",
            "/tw-v2/interaction/blocked-accounts",
            "/tw-v2/interaction/muted-accounts",
            "/tw-v2/interaction/follow-requests",
            "/tw-v2/interaction/notifications",
        }:
            return httpx2.Response(
                200, json={"data": [], "pagination": {"nextCursor": None, "prevCursor": None}}
            )
        return httpx2.Response(200, json={"data": {"id": "1", "action": "ok", "success": True}})

    async with AsyncTweetAPI(
        "test-key",
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(handler)),
    ) as client:
        post = PostResource(client)
        interaction = InteractionResource(client)
        profile = ProfileResource(client)
        auth = AuthResource(client)

        await post.create_post(
            auth_token="tok",
            text="hello",
            proxy="http://p:8080",
            poll=PollInput(choices=["a", "b"], duration_minutes=60),
            reply_option=ReplyOptionInput(mode="verified"),
        )
        up = await post.upload_media(
            auth_token="tok",
            proxy="http://p:8080",
            media=UploadMediaInput(url="https://example.com/a.jpg"),
        )
        assert up.data.media_id == "99"
        await post.create_post_with_media(
            auth_token="tok",
            text="pic",
            media=[TweetMediaInput(media_id="99")],
            proxy="http://p:8080",
        )
        st = await post.get_media_status(auth_token="tok", proxy="http://p:8080", media_id="99")
        assert st.data.state == "succeeded"

        await interaction.favorite_post(auth_token="tok", tweet_id="10")
        await interaction.follow(auth_token="tok", user_id="2")
        analytics = await interaction.get_user_analytics(auth_token="tok")
        assert analytics.data == {"impressions": 42}

        await profile.avatar(
            auth_token="tok",
            media=ProfileMediaInput(url="https://example.com/av.png"),
        )
        pr = await profile.set_privacy(auth_token="tok", is_private=True)
        assert pr.data.is_private is True

        login = await auth.login(
            username="u",
            password="p",
            proxy="http://p:8080",
            country="US",
        )
        assert login.data.cookies["auth_token"] == "tok"

    assert recorded[0][2]["poll"] == {"choices": ["a", "b"], "durationMinutes": 60}
    assert recorded[0][2]["replyOption"] == {"mode": "verified"}
    # upload_media, create_post_with_media, profile.avatar should use media_timeout (120.0)
    assert recorded[1][3] == 120.0
    assert recorded[2][3] == 120.0
    assert recorded[7][3] == 120.0


async def test_write_post_non_retryable_on_500() -> None:
    calls = 0

    def handler(_request: httpx2.Request) -> httpx2.Response:
        nonlocal calls
        calls += 1
        return httpx2.Response(500, json={"statusCode": 500, "message": "err"})

    async with AsyncTweetAPI(
        "test-key",
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(handler)),
    ) as client:
        with pytest.raises(ServerError):
            await PostResource(client).delete_post(auth_token="tok", tweet_id="1")
    assert calls == 1

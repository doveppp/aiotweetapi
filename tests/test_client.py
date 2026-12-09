from __future__ import annotations

import asyncio
from typing import Any

import httpx2
import pytest

from aiotweetapi.client import AsyncTweetAPI
from aiotweetapi.errors import ErrorCode, NetworkError, RateLimitError, ServerError
from aiotweetapi.models import TweetMediaInput
from aiotweetapi.resources._base import dump_input, join_csv


def test_empty_api_key_and_safe_repr() -> None:
    with pytest.raises(ValueError, match="api_key is required"):
        AsyncTweetAPI("")

    client = AsyncTweetAPI("super-secret-key-12345")
    text = repr(client)
    assert "super-secret-key-12345" not in text
    assert "AsyncTweetAPI" in text


async def test_client_lifecycle_injected_vs_owned() -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        assert request.headers["X-API-Key"] == "test-key"
        return httpx2.Response(200, json={"ok": True})

    injected = httpx2.AsyncClient(transport=httpx2.MockTransport(handler))
    async with AsyncTweetAPI("test-key", http_client=injected) as client:
        data = await client._get("/tw-v2/ping")
        assert data == {"ok": True}
    assert not injected.is_closed
    await injected.aclose()

    owned = AsyncTweetAPI("test-key")
    assert not owned._client.is_closed
    await owned.aclose()
    assert owned._client.is_closed


async def test_write_post_retry_rules(monkeypatch: pytest.MonkeyPatch) -> None:
    sleeps: list[float] = []

    async def fake_sleep(delay: float) -> None:
        sleeps.append(delay)

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    # 1) NetworkError on write POST -> no retry
    calls = 0

    def network_fail(request: httpx2.Request) -> httpx2.Response:
        nonlocal calls
        calls += 1
        raise httpx2.ConnectError("connection dropped", request=request)

    async with AsyncTweetAPI(
        "test-key",
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(network_fail)),
    ) as client:
        with pytest.raises(NetworkError):
            await client._post("/tw-v2/interaction/create-post", {"text": "hi"}, read=False)
    assert calls == 1

    # 2) HTTP 500 on write POST -> no retry
    calls = 0

    def server_500(request: httpx2.Request) -> httpx2.Response:
        nonlocal calls
        calls += 1
        return httpx2.Response(500, json={"statusCode": 500, "message": "boom"})

    async with AsyncTweetAPI(
        "test-key",
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(server_500)),
    ) as client:
        with pytest.raises(ServerError):
            await client._post("/tw-v2/interaction/create-post", {"text": "hi"}, read=False)
    assert calls == 1

    # 3) HTTP 429 with Retry-After on write POST -> retries and caps delay at max_retry_delay
    calls = 0

    def rate_limited_then_ok(request: httpx2.Request) -> httpx2.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx2.Response(
                429,
                json={"statusCode": 429, "message": "slow down", "code": "RATE_LIMITED"},
                headers={"Retry-After": "999"},
            )
        return httpx2.Response(200, json={"data": {"id": "1"}})

    async with AsyncTweetAPI(
        "test-key",
        max_retry_delay=5.0,
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(rate_limited_then_ok)),
    ) as client:
        res = await client._post("/tw-v2/interaction/create-post", {"text": "hi"}, read=False)
        assert res == {"data": {"id": "1"}}
    assert calls == 2
    assert sleeps == [5.0]

    # 4) Non-retryable code QUOTA_EXHAUSTED -> no retry even with Retry-After
    calls = 0

    def quota_exhausted(request: httpx2.Request) -> httpx2.Response:
        nonlocal calls
        calls += 1
        return httpx2.Response(
            429,
            json={"statusCode": 429, "message": "No credits", "code": "QUOTA_EXHAUSTED"},
            headers={"Retry-After": "10"},
        )

    async with AsyncTweetAPI(
        "test-key",
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(quota_exhausted)),
    ) as client:
        with pytest.raises(RateLimitError) as exc_info:
            await client._post("/tw-v2/interaction/create-post", {"text": "hi"}, read=False)
        assert exc_info.value.code == ErrorCode.QUOTA_EXHAUSTED
    assert calls == 1


async def test_read_retry_rate_limit_headers_and_media_timeout(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fake_sleep(_delay: float) -> None:
        return None

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    attempts = 0
    seen_timeouts: list[Any] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        nonlocal attempts
        attempts += 1
        seen_timeouts.append(request.extensions.get("timeout"))
        if attempts == 1:
            return httpx2.Response(503, json={"statusCode": 503, "message": "busy"})
        return httpx2.Response(
            200,
            json={"ok": True},
            headers={
                "x-ratelimit-limit": "100",
                "x-ratelimit-remaining": "99",
                "x-ratelimit-reset": "1700000000",
            },
        )

    async with AsyncTweetAPI(
        "test-key",
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(handler)),
    ) as client:
        res = await client._get("/tw-v2/user/by-username", {"username": "x", "unused": None})
        assert res == {"ok": True}
        assert attempts == 2
        assert client.rate_limit_info is not None
        assert client.rate_limit_info.limit == 100
        assert client.rate_limit_info.remaining == 99

        await client._post("/tw-v2/interaction/upload-media", {"media": {}}, upload=True)
        assert seen_timeouts[-1]["read"] == 120.0


def test_base_resource_helpers() -> None:
    assert join_csv("a,b") == "a,b"
    assert join_csv(["a", "b", "c"]) == "a,b,c"
    assert dump_input(None) is None
    assert dump_input({"mediaId": "1"}) == {"mediaId": "1"}
    assert dump_input(TweetMediaInput(media_id="2", alt_text="hi")) == {
        "mediaId": "2",
        "altText": "hi",
    }

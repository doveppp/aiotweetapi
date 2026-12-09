from __future__ import annotations

import httpx2

from aiotweetapi.client import AsyncTweetAPI
from aiotweetapi.resources.account import AccountResource
from aiotweetapi.resources.explore import ExploreResource
from aiotweetapi.resources.space import SpaceResource
from aiotweetapi.resources.trends import TrendsResource
from aiotweetapi.resources.tweet import TweetResource
from aiotweetapi.resources.user import UserResource


async def test_user_and_tweet_read_endpoints() -> None:
    seen: list[tuple[str, str, dict[str, str]]] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.append((request.method, request.url.path, dict(request.url.params)))
        path = request.url.path
        if path == "/tw-v2/user/by-username":
            return httpx2.Response(200, json={"data": {"id": "1", "username": "elonmusk"}})
        if path in {"/tw-v2/user/by-usernames", "/tw-v2/user/by-ids"}:
            return httpx2.Response(200, json={"data": [{"id": "1", "username": "a"}]})
        if path == "/tw-v2/user/friendship":
            return httpx2.Response(200, json={"data": {"following": True, "followedBy": False}})
        if path == "/tw-v2/user/about-account":
            return httpx2.Response(200, json={"data": {"id": "1", "username": "elonmusk"}})
        if path == "/tw-v2/tweet/details":
            return httpx2.Response(
                200,
                json={
                    "data": {"tweet": {"id": "10", "text": "hi"}, "ancestors": [], "replies": []}
                },
            )
        if path == "/tw-v2/tweet/details-by-ids":
            return httpx2.Response(
                200, json={"data": {"tweets": [{"id": "10", "text": "hi"}, None]}}
            )
        if path == "/tw-v2/tweet/translate":
            return httpx2.Response(200, json={"data": "你好"})
        return httpx2.Response(
            200, json={"data": [], "pagination": {"nextCursor": None, "prevCursor": None}}
        )

    async with AsyncTweetAPI(
        "test-key",
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(handler)),
    ) as client:
        user_res = UserResource(client)
        tweet_res = TweetResource(client)

        u = await user_res.get_by_username(username="elonmusk")
        assert u.data.username == "elonmusk"
        await user_res.get_by_usernames(usernames=["a", "b"])
        await user_res.get_by_user_ids(user_ids=["1", "2"])
        await user_res.get_tweets(user_id="1", cursor="c1")
        rel = await user_res.check_follow(subject_id="1", target_id="2")
        assert rel.data is not None and rel.data.following is True
        about = await user_res.about_account(username="elonmusk")
        assert about.data.username == "elonmusk"

        td = await tweet_res.get_details_and_conversation(tweet_id="10")
        assert td.data.tweet is not None and td.data.tweet.id == "10"
        tl = await tweet_res.get_details_by_ids(ids=["10", "11"])
        assert tl.data.tweets[1] is None
        tr = await tweet_res.translate(tweet_id="10", dst_lang="zh")
        assert tr.data == "你好"

    assert ("GET", "/tw-v2/user/by-usernames", {"usernames": "a,b"}) in seen
    assert ("GET", "/tw-v2/user/by-ids", {"userIds": "1,2"}) in seen
    assert ("GET", "/tw-v2/tweet/details-by-ids", {"ids": "10,11"}) in seen
    assert ("POST", "/tw-v2/tweet/translate", {}) in seen


async def test_explore_trends_space_account_endpoints() -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        path = request.url.path
        if path == "/tw-v2/search":
            return httpx2.Response(
                200,
                json={
                    "data": [{"id": "1", "text": "python"}],
                    "pagination": {"nextCursor": None, "prevCursor": None},
                },
            )
        if path == "/tw-v2/trends":
            return httpx2.Response(
                200,
                json={
                    "data": {
                        "location": {"woeid": 1, "name": "Worldwide"},
                        "asOf": None,
                        "createdAt": "2026-01-01T00:00:00Z",
                        "trends": [{"name": "#Python", "query": "Python", "promoted": False}],
                    }
                },
            )
        if path == "/tw-v2/trends/locations":
            return httpx2.Response(
                200, json={"data": [{"woeid": 1, "name": "Worldwide", "placeType": {"code": 19}}]}
            )
        if path == "/tw-v2/space/by-id":
            return httpx2.Response(200, json={"data": {"id": "sp1", "state": "Running"}})
        if path == "/tw-v2/space/stream-url":
            return httpx2.Response(
                200,
                json={
                    "data": {
                        "hlsUrl": "https://example.com/a.m3u8",
                        "status": "ok",
                        "streamType": "hls",
                    }
                },
            )
        if path == "/tw-v2/account/usage":
            return httpx2.Response(200, json={"data": {"availableUnits": 500}})
        return httpx2.Response(404, json={"statusCode": 404, "message": "not found"})

    async with AsyncTweetAPI(
        "test-key",
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(handler)),
    ) as client:
        s = await ExploreResource(client).search(query="python", type="Top")
        assert len(s.data) == 1
        t = await TrendsResource(client).get(woeid=1)
        assert t.data.location.woeid == 1
        assert t.data.trends[0].name == "#Python"
        locs = await TrendsResource(client).get_locations()
        assert locs.data[0].woeid == 1
        sp = await SpaceResource(client).get_by_id(space_id="sp1")
        assert sp.data.state == "Running"
        st = await SpaceResource(client).get_stream_url(media_key="mk1")
        assert st.data.hls_url == "https://example.com/a.m3u8"
        acc = await AccountResource(client).get_usage()
        assert acc.data.available_units == 500

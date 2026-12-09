from __future__ import annotations

from aiotweetapi.models import (
    CommunityMember,
    DmConversationResponse,
    DmInboxResponse,
    DmMediaInput,
    FlexibleDataResponse,
    PollInput,
    ProfileMediaInput,
    SearchResponse,
    TrendsResponse,
    Tweet,
    TweetDetailsResponse,
    TweetLookupResponse,
    TweetMediaInput,
    UploadMediaInput,
    UploadMediaResponse,
    User,
)


def test_camel_to_snake_and_extra_allow() -> None:
    user = User.model_validate(
        {
            "id": "44196397",
            "username": "elonmusk",
            "followerCount": 200000000,
            "futureUpstreamField": {"nested": True},
        }
    )
    assert user.id == "44196397"
    assert user.username == "elonmusk"
    assert user.follower_count == 200000000
    assert user.model_extra == {"futureUpstreamField": {"nested": True}}


def test_search_response_polymorphic_and_tweet_lookup_null_slots() -> None:
    search = SearchResponse.model_validate(
        {
            "data": [
                {"id": "1", "text": "hello", "author": {"id": "2", "username": "a"}},
                {"id": "3", "username": "bob", "followerCount": 10},
                {"unexpectedShape": 42},
            ],
            "pagination": {"nextCursor": "c2", "prevCursor": None},
        }
    )
    assert isinstance(search.data[0], Tweet)
    assert isinstance(search.data[1], User)
    assert isinstance(search.data[2], dict)
    assert search.pagination.next_cursor == "c2"

    lookup = TweetLookupResponse.model_validate(
        {"data": {"tweets": [None, {"id": "9", "text": "ok"}]}}
    )
    assert lookup.data.tweets[0] is None
    assert isinstance(lookup.data.tweets[1], Tweet)


def test_tweet_details_cursor_page_and_open_models() -> None:
    details = TweetDetailsResponse.model_validate(
        {"data": {"tweet": None, "ancestors": [], "replies": [{"id": "10", "text": "reply"}]}}
    )
    assert details.data.tweet is None
    assert len(details.data.replies) == 1

    inbox = DmInboxResponse.model_validate({"inboxInitialState": {"entries": []}})
    assert inbox.model_extra == {"inboxInitialState": {"entries": []}}

    flex = FlexibleDataResponse.model_validate({"data": {"totalImpressions": 1234}})
    assert flex.data == {"totalImpressions": 1234}


def test_request_inputs_dump_camel_case_exclude_none() -> None:
    poll = PollInput(choices=["Yes", "No"], duration_minutes=60)
    assert poll.model_dump(by_alias=True, exclude_none=True) == {
        "choices": ["Yes", "No"],
        "durationMinutes": 60,
    }
    media = TweetMediaInput(media_id="123456")
    assert media.model_dump(by_alias=True, exclude_none=True) == {"media_id": "123456"}

    up = UploadMediaInput(url="https://example.com/a.jpg", type="image/jpeg")
    assert up.model_dump(by_alias=True, exclude_none=True) == {
        "url": "https://example.com/a.jpg",
        "type": "image/jpeg",
    }

    prof = ProfileMediaInput(data="YWJj", type="image/png")
    assert prof.model_dump(by_alias=True, exclude_none=True) == {
        "data": "YWJj",
        "type": "image/png",
    }

    dm_m = DmMediaInput(url="https://example.com/a.jpg", type="image/jpeg")
    assert dm_m.model_dump(by_alias=True, exclude_none=True) == {
        "url": "https://example.com/a.jpg",
        "type": "image/jpeg",
    }


def test_trends_response_and_nullable_open_fields() -> None:
    trends = TrendsResponse.model_validate(
        {
            "data": {
                "location": {"woeid": 1, "name": "Worldwide"},
                "asOf": None,
                "createdAt": "2026-01-01T00:00:00Z",
                "trends": [{"name": "#Python", "query": "Python", "promoted": False}],
            }
        }
    )
    assert trends.data.location.woeid == 1
    assert trends.data.trends[0].name == "#Python"

    dm_conv = DmConversationResponse.model_validate(
        {"messages": [], "users": [], "conversationInfo": None, "cursor": None, "hasMore": False}
    )
    assert dm_conv.conversation_info is None

    cm = CommunityMember.model_validate({"user": None, "role": "member"})
    assert cm.user is None

    details = TweetDetailsResponse.model_validate(
        {
            "data": {
                "tweet": None,
                "ancestors": [],
                "replies": [],
                "nextCursor": "c_next",
            }
        }
    )
    assert details.data.next_cursor == "c_next"

    up_resp = UploadMediaResponse.model_validate(
        {
            "data": {
                "mediaId": "99",
                "mediaKey": "3_99",
                "type": "image",
                "size": 1024,
                "state": "succeeded",
                "progressPercent": 100,
                "checkAfterSecs": None,
                "expiresAfterSecs": 86400,
            }
        }
    )
    assert up_resp.data.state == "succeeded"
    assert up_resp.data.progress_percent == 100


def test_search_response_malformed_tweet_like_dict_falls_back() -> None:
    search = SearchResponse.model_validate(
        {
            "data": [
                {"text": "missing id field"},
                {"username": "missing_id_user"},
            ],
            "pagination": {"nextCursor": None, "prevCursor": None},
        }
    )
    assert search.data == [{"text": "missing id field"}, {"username": "missing_id_user"}]

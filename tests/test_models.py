from __future__ import annotations

from aiotweetapi.models import (
    DmInboxResponse,
    FlexibleDataResponse,
    PollInput,
    SearchResponse,
    Tweet,
    TweetDetailsResponse,
    TweetLookupResponse,
    TweetMediaInput,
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
    media = TweetMediaInput(media_id="123456", alt_text="photo")
    assert media.model_dump(by_alias=True, exclude_none=True) == {
        "mediaId": "123456",
        "altText": "photo",
    }

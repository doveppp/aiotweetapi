"""Account interaction resource endpoints."""

from __future__ import annotations

from ..models.common import (
    ActionResponse,
    FlexibleDataResponse,
    IdPageResponse,
    NotificationPageResponse,
)
from ..models.tweet import TweetPageResponse
from ..models.user import UserPageResponse
from ._base import BaseResource, EndpointSpec


class InteractionResource(BaseResource):
    """Likes, retweets, bookmarks, follows, blocks, mutes, notifications, and analytics."""

    ENDPOINT_SPECS = (
        EndpointSpec("GET", "/tw-v2/interaction/bookmarks", ("authToken",)),
        EndpointSpec("GET", "/tw-v2/interaction/likes", ("authToken", "userId")),
        EndpointSpec("GET", "/tw-v2/interaction/blocked-accounts", ("authToken",)),
        EndpointSpec("GET", "/tw-v2/interaction/muted-accounts", ("authToken",)),
        EndpointSpec("GET", "/tw-v2/interaction/follow-requests", ("authToken",)),
        EndpointSpec("POST", "/tw-v2/interaction/accept-follow-request"),
        EndpointSpec("POST", "/tw-v2/interaction/deny-follow-request"),
        EndpointSpec("POST", "/tw-v2/interaction/like-post"),
        EndpointSpec("POST", "/tw-v2/interaction/unlike-post"),
        EndpointSpec("POST", "/tw-v2/interaction/retweet"),
        EndpointSpec("POST", "/tw-v2/interaction/delete-retweet"),
        EndpointSpec("POST", "/tw-v2/interaction/bookmark"),
        EndpointSpec("POST", "/tw-v2/interaction/delete-bookmark"),
        EndpointSpec("POST", "/tw-v2/interaction/vote-poll"),
        EndpointSpec("POST", "/tw-v2/interaction/follow"),
        EndpointSpec("POST", "/tw-v2/interaction/unfollow"),
        EndpointSpec("POST", "/tw-v2/interaction/remove-follower"),
        EndpointSpec("POST", "/tw-v2/interaction/block"),
        EndpointSpec("POST", "/tw-v2/interaction/unblock"),
        EndpointSpec("POST", "/tw-v2/interaction/mute"),
        EndpointSpec("POST", "/tw-v2/interaction/unmute"),
        EndpointSpec("GET", "/tw-v2/interaction/notifications", ("authToken",)),
        EndpointSpec("GET", "/tw-v2/interaction/user-analytics", ("authToken",)),
    )

    async def get_bookmarks(
        self,
        *,
        auth_token: str,
        cursor: str | None = None,
        proxy: str | None = None,
    ) -> TweetPageResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/bookmarks",
            {"authToken": auth_token, "cursor": cursor, "proxy": proxy},
        )
        return TweetPageResponse.model_validate(raw)

    async def get_likes(
        self,
        *,
        auth_token: str,
        user_id: str,
        cursor: str | None = None,
        proxy: str | None = None,
    ) -> TweetPageResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/likes",
            {"authToken": auth_token, "userId": user_id, "cursor": cursor, "proxy": proxy},
        )
        return TweetPageResponse.model_validate(raw)

    async def get_blocked_accounts(
        self,
        *,
        auth_token: str,
        cursor: str | None = None,
        proxy: str | None = None,
    ) -> UserPageResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/blocked-accounts",
            {"authToken": auth_token, "cursor": cursor, "proxy": proxy},
        )
        return UserPageResponse.model_validate(raw)

    async def get_muted_accounts(
        self,
        *,
        auth_token: str,
        cursor: str | None = None,
        proxy: str | None = None,
    ) -> UserPageResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/muted-accounts",
            {"authToken": auth_token, "cursor": cursor, "proxy": proxy},
        )
        return UserPageResponse.model_validate(raw)

    async def get_follow_requests(
        self,
        *,
        auth_token: str,
        cursor: str | None = None,
        count: int | None = None,
        proxy: str | None = None,
    ) -> IdPageResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/follow-requests",
            {"authToken": auth_token, "cursor": cursor, "count": count, "proxy": proxy},
        )
        return IdPageResponse.model_validate(raw)

    async def accept_follow_request(
        self,
        *,
        auth_token: str,
        user_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/accept-follow-request",
            {"authToken": auth_token, "userId": user_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def deny_follow_request(
        self,
        *,
        auth_token: str,
        user_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/deny-follow-request",
            {"authToken": auth_token, "userId": user_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def favorite_post(
        self,
        *,
        auth_token: str,
        tweet_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/like-post",
            {"authToken": auth_token, "tweetId": tweet_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def unfavorite_post(
        self,
        *,
        auth_token: str,
        tweet_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/unlike-post",
            {"authToken": auth_token, "tweetId": tweet_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def retweet(
        self,
        *,
        auth_token: str,
        tweet_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/retweet",
            {"authToken": auth_token, "tweetId": tweet_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def delete_retweet(
        self,
        *,
        auth_token: str,
        tweet_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/delete-retweet",
            {"authToken": auth_token, "tweetId": tweet_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def bookmark(
        self,
        *,
        auth_token: str,
        tweet_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/bookmark",
            {"authToken": auth_token, "tweetId": tweet_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def delete_bookmark(
        self,
        *,
        auth_token: str,
        tweet_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/delete-bookmark",
            {"authToken": auth_token, "tweetId": tweet_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def vote_poll(
        self,
        *,
        auth_token: str,
        tweet_id: str,
        choice: int,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/vote-poll",
            {"authToken": auth_token, "tweetId": tweet_id, "choice": choice, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def follow(
        self,
        *,
        auth_token: str,
        user_id: str,
        username: str | None = None,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/follow",
            {"authToken": auth_token, "userId": user_id, "username": username, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def unfollow(
        self,
        *,
        auth_token: str,
        user_id: str,
        username: str | None = None,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/unfollow",
            {"authToken": auth_token, "userId": user_id, "username": username, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def remove_follower(
        self,
        *,
        auth_token: str,
        user_id: str,
        username: str | None = None,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/remove-follower",
            {"authToken": auth_token, "userId": user_id, "username": username, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def block(
        self,
        *,
        auth_token: str,
        user_id: str,
        username: str | None = None,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/block",
            {"authToken": auth_token, "userId": user_id, "username": username, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def unblock(
        self,
        *,
        auth_token: str,
        user_id: str,
        username: str | None = None,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/unblock",
            {"authToken": auth_token, "userId": user_id, "username": username, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def mute(
        self,
        *,
        auth_token: str,
        user_id: str,
        username: str | None = None,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/mute",
            {"authToken": auth_token, "userId": user_id, "username": username, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def unmute(
        self,
        *,
        auth_token: str,
        user_id: str,
        username: str | None = None,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/interaction/unmute",
            {"authToken": auth_token, "userId": user_id, "username": username, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def add_member_to_list(
        self,
        *,
        auth_token: str,
        list_id: str,
        user_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/list/add-member",
            {"authToken": auth_token, "listId": list_id, "userId": user_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def remove_member_from_list(
        self,
        *,
        auth_token: str,
        list_id: str,
        user_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/list/remove-member",
            {"authToken": auth_token, "listId": list_id, "userId": user_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def get_notifications(
        self,
        *,
        auth_token: str,
        timeline_type: str | None = None,
        count: int | None = None,
        cursor: str | None = None,
        proxy: str | None = None,
    ) -> NotificationPageResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/notifications",
            {
                "authToken": auth_token,
                "timelineType": timeline_type,
                "count": count,
                "cursor": cursor,
                "proxy": proxy,
            },
        )
        return NotificationPageResponse.model_validate(raw)

    async def get_user_analytics(
        self,
        *,
        auth_token: str,
        to_time: str | None = None,
        from_time: str | None = None,
        granularity: str | None = None,
        show_verified_followers: bool | None = None,
        proxy: str | None = None,
    ) -> FlexibleDataResponse:
        raw = await self._client._get(
            "/tw-v2/interaction/user-analytics",
            {
                "authToken": auth_token,
                "toTime": to_time,
                "fromTime": from_time,
                "granularity": granularity,
                "showVerifiedFollowers": show_verified_followers,
                "proxy": proxy,
            },
        )
        return FlexibleDataResponse.model_validate(raw)

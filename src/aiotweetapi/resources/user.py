"""User resource endpoints."""

from __future__ import annotations

from collections.abc import Sequence

from ..models.common import IdPageResponse
from ..models.list_ import ListPageResponse
from ..models.tweet import TweetPageResponse
from ..models.user import (
    AboutAccountResponse,
    RelationshipResponse,
    UserArrayResponse,
    UserPageResponse,
    UserResponse,
)
from ._base import BaseResource, EndpointSpec, join_csv


class UserResource(BaseResource):
    """User profiles, timelines, followers, lists, and relationships."""

    ENDPOINT_SPECS = (
        EndpointSpec("GET", "/tw-v2/user/by-username", ("username",)),
        EndpointSpec("GET", "/tw-v2/user/by-usernames", ("usernames",)),
        EndpointSpec("GET", "/tw-v2/user/by-id", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/by-ids", ("userIds",)),
        EndpointSpec("GET", "/tw-v2/user/tweets", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/tweets-and-replies", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/posts", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/replies", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/reposts", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/photos", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/videos", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/highlights", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/articles", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/following", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/followers", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/verified-followers", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/subscriptions", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/following-list", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/followers-list", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/following-ids", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/followers-ids", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/friendship", ("subjectId", "targetId")),
        EndpointSpec("GET", "/tw-v2/user/about-account", ("username",)),
        EndpointSpec("GET", "/tw-v2/user/affiliates", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/lists", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/list-memberships", ("userId",)),
        EndpointSpec("GET", "/tw-v2/user/similar-accounts", ("userId",)),
    )

    async def get_by_username(self, *, username: str) -> UserResponse:
        raw = await self._client._get("/tw-v2/user/by-username", {"username": username})
        return UserResponse.model_validate(raw)

    async def get_by_usernames(self, *, usernames: str | Sequence[str]) -> UserArrayResponse:
        raw = await self._client._get(
            "/tw-v2/user/by-usernames", {"usernames": join_csv(usernames)}
        )
        return UserArrayResponse.model_validate(raw)

    async def get_by_user_id(self, *, user_id: str) -> UserResponse:
        raw = await self._client._get("/tw-v2/user/by-id", {"userId": user_id})
        return UserResponse.model_validate(raw)

    async def get_by_user_ids(self, *, user_ids: str | Sequence[str]) -> UserArrayResponse:
        raw = await self._client._get("/tw-v2/user/by-ids", {"userIds": join_csv(user_ids)})
        return UserArrayResponse.model_validate(raw)

    async def get_tweets(self, *, user_id: str, cursor: str | None = None) -> TweetPageResponse:
        raw = await self._client._get("/tw-v2/user/tweets", {"userId": user_id, "cursor": cursor})
        return TweetPageResponse.model_validate(raw)

    async def get_tweets_and_replies(
        self,
        *,
        user_id: str,
        cursor: str | None = None,
        sort_by: str | None = None,
    ) -> TweetPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/tweets-and-replies",
            {"userId": user_id, "cursor": cursor, "sortBy": sort_by},
        )
        return TweetPageResponse.model_validate(raw)

    async def get_posts(
        self,
        *,
        user_id: str,
        cursor: str | None = None,
        sort_by: str | None = None,
    ) -> TweetPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/posts",
            {"userId": user_id, "cursor": cursor, "sortBy": sort_by},
        )
        return TweetPageResponse.model_validate(raw)

    async def get_replies(self, *, user_id: str, cursor: str | None = None) -> TweetPageResponse:
        raw = await self._client._get("/tw-v2/user/replies", {"userId": user_id, "cursor": cursor})
        return TweetPageResponse.model_validate(raw)

    async def get_reposts(self, *, user_id: str, cursor: str | None = None) -> TweetPageResponse:
        raw = await self._client._get("/tw-v2/user/reposts", {"userId": user_id, "cursor": cursor})
        return TweetPageResponse.model_validate(raw)

    async def get_photos(self, *, user_id: str, cursor: str | None = None) -> TweetPageResponse:
        raw = await self._client._get("/tw-v2/user/photos", {"userId": user_id, "cursor": cursor})
        return TweetPageResponse.model_validate(raw)

    async def get_videos(self, *, user_id: str, cursor: str | None = None) -> TweetPageResponse:
        raw = await self._client._get("/tw-v2/user/videos", {"userId": user_id, "cursor": cursor})
        return TweetPageResponse.model_validate(raw)

    async def get_highlights(
        self,
        *,
        user_id: str,
        cursor: str | None = None,
        sort_by: str | None = None,
    ) -> TweetPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/highlights",
            {"userId": user_id, "cursor": cursor, "sortBy": sort_by},
        )
        return TweetPageResponse.model_validate(raw)

    async def get_articles(self, *, user_id: str, cursor: str | None = None) -> TweetPageResponse:
        raw = await self._client._get("/tw-v2/user/articles", {"userId": user_id, "cursor": cursor})
        return TweetPageResponse.model_validate(raw)

    async def get_following(self, *, user_id: str, cursor: str | None = None) -> UserPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/following",
            {"userId": user_id, "cursor": cursor},
        )
        return UserPageResponse.model_validate(raw)

    async def get_followers(self, *, user_id: str, cursor: str | None = None) -> UserPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/followers",
            {"userId": user_id, "cursor": cursor},
        )
        return UserPageResponse.model_validate(raw)

    async def get_verified_followers(
        self, *, user_id: str, cursor: str | None = None
    ) -> UserPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/verified-followers",
            {"userId": user_id, "cursor": cursor},
        )
        return UserPageResponse.model_validate(raw)

    async def get_subscriptions(
        self, *, user_id: str, cursor: str | None = None
    ) -> UserPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/subscriptions",
            {"userId": user_id, "cursor": cursor},
        )
        return UserPageResponse.model_validate(raw)

    async def get_following_v1(
        self,
        *,
        user_id: str,
        count: str | int | None = None,
        cursor: str | None = None,
    ) -> UserPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/following-list",
            {
                "userId": user_id,
                "count": str(count) if count is not None else None,
                "cursor": cursor,
            },
        )
        return UserPageResponse.model_validate(raw)

    async def get_followers_v1(
        self,
        *,
        user_id: str,
        count: str | int | None = None,
        cursor: str | None = None,
    ) -> UserPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/followers-list",
            {
                "userId": user_id,
                "count": str(count) if count is not None else None,
                "cursor": cursor,
            },
        )
        return UserPageResponse.model_validate(raw)

    async def get_following_ids(
        self,
        *,
        user_id: str,
        count: str | int | None = None,
        cursor: str | None = None,
    ) -> IdPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/following-ids",
            {
                "userId": user_id,
                "count": str(count) if count is not None else None,
                "cursor": cursor,
            },
        )
        return IdPageResponse.model_validate(raw)

    async def get_followers_ids(
        self,
        *,
        user_id: str,
        count: str | int | None = None,
        cursor: str | None = None,
    ) -> IdPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/followers-ids",
            {
                "userId": user_id,
                "count": str(count) if count is not None else None,
                "cursor": cursor,
            },
        )
        return IdPageResponse.model_validate(raw)

    async def check_follow(self, *, subject_id: str, target_id: str) -> RelationshipResponse:
        raw = await self._client._get(
            "/tw-v2/user/friendship",
            {"subjectId": subject_id, "targetId": target_id},
        )
        return RelationshipResponse.model_validate(raw)

    async def about_account(self, *, username: str) -> AboutAccountResponse:
        raw = await self._client._get("/tw-v2/user/about-account", {"username": username})
        return AboutAccountResponse.model_validate(raw)

    async def get_affiliates(self, *, user_id: str, cursor: str | None = None) -> UserPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/affiliates",
            {"userId": user_id, "cursor": cursor},
        )
        return UserPageResponse.model_validate(raw)

    async def get_lists(self, *, user_id: str, cursor: str | None = None) -> ListPageResponse:
        raw = await self._client._get("/tw-v2/user/lists", {"userId": user_id, "cursor": cursor})
        return ListPageResponse.model_validate(raw)

    async def get_list_memberships(
        self, *, user_id: str, cursor: str | None = None
    ) -> ListPageResponse:
        raw = await self._client._get(
            "/tw-v2/user/list-memberships",
            {"userId": user_id, "cursor": cursor},
        )
        return ListPageResponse.model_validate(raw)

    async def get_similar_accounts(self, *, user_id: str) -> UserPageResponse:
        raw = await self._client._get("/tw-v2/user/similar-accounts", {"userId": user_id})
        return UserPageResponse.model_validate(raw)

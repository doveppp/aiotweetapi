"""List resource endpoints."""

from __future__ import annotations

from ..models.common import ActionResponse
from ..models.list_ import ListPageResponse, ListResponse
from ..models.tweet import TweetPageResponse
from ..models.user import UserPageResponse
from ._base import BaseResource, EndpointSpec


class ListResource(BaseResource):
    """Twitter/X List lookup, search, creation, and membership management."""

    ENDPOINT_SPECS = (
        EndpointSpec("GET", "/tw-v2/list/details", ("listId",)),
        EndpointSpec("GET", "/tw-v2/list/tweets", ("listId",)),
        EndpointSpec("GET", "/tw-v2/list/members", ("listId",)),
        EndpointSpec("GET", "/tw-v2/list/followers", ("listId",)),
        EndpointSpec("GET", "/tw-v2/list/search", ("query",)),
        EndpointSpec("POST", "/tw-v2/list/create"),
        EndpointSpec("POST", "/tw-v2/list/delete"),
        EndpointSpec("POST", "/tw-v2/list/add-member"),
        EndpointSpec("POST", "/tw-v2/list/remove-member"),
    )

    async def get_details(self, *, list_id: str) -> ListResponse:
        raw = await self._client._get("/tw-v2/list/details", {"listId": list_id})
        return ListResponse.model_validate(raw)

    async def get_tweets(self, *, list_id: str, cursor: str | None = None) -> TweetPageResponse:
        raw = await self._client._get("/tw-v2/list/tweets", {"listId": list_id, "cursor": cursor})
        return TweetPageResponse.model_validate(raw)

    async def get_members(self, *, list_id: str, cursor: str | None = None) -> UserPageResponse:
        raw = await self._client._get("/tw-v2/list/members", {"listId": list_id, "cursor": cursor})
        return UserPageResponse.model_validate(raw)

    async def get_followers(self, *, list_id: str, cursor: str | None = None) -> UserPageResponse:
        raw = await self._client._get(
            "/tw-v2/list/followers",
            {"listId": list_id, "cursor": cursor},
        )
        return UserPageResponse.model_validate(raw)

    async def search(self, *, query: str, cursor: str | None = None) -> ListPageResponse:
        raw = await self._client._get("/tw-v2/list/search", {"query": query, "cursor": cursor})
        return ListPageResponse.model_validate(raw)

    async def create(
        self,
        *,
        auth_token: str,
        name: str,
        description: str = "",
        is_private: bool = True,
        proxy: str | None = None,
    ) -> ListResponse:
        raw = await self._client._post(
            "/tw-v2/list/create",
            {
                "authToken": auth_token,
                "name": name,
                "description": description,
                "isPrivate": is_private,
                "proxy": proxy,
            },
            read=False,
        )
        return ListResponse.model_validate(raw)

    async def delete(
        self,
        *,
        auth_token: str,
        list_id: str,
        proxy: str | None = None,
    ) -> ActionResponse:
        raw = await self._client._post(
            "/tw-v2/list/delete",
            {"authToken": auth_token, "listId": list_id, "proxy": proxy},
            read=False,
        )
        return ActionResponse.model_validate(raw)

    async def add_member(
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

    async def remove_member(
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

"""Explore / search resource endpoints."""

from __future__ import annotations

from ..models.tweet import SearchResponse
from ._base import BaseResource, EndpointSpec


class ExploreResource(BaseResource):
    """Search tweets and users."""

    ENDPOINT_SPECS = (EndpointSpec("GET", "/tw-v2/search", ("query", "type")),)

    async def search(
        self,
        *,
        query: str,
        type: str,
        cursor: str | None = None,
    ) -> SearchResponse:
        """Search tweets or users by query and search type (e.g. Top, Latest, People)."""
        raw = await self._client._get(
            "/tw-v2/search",
            {"query": query, "type": type, "cursor": cursor},
        )
        return SearchResponse.model_validate(raw)

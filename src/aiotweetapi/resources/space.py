"""Spaces resource endpoints."""

from __future__ import annotations

from ..models.space import SpaceResponse, SpaceStreamResponse
from ._base import BaseResource, EndpointSpec


class SpaceResource(BaseResource):
    """Twitter/X Spaces lookup operations."""

    ENDPOINT_SPECS = (
        EndpointSpec("GET", "/tw-v2/space/by-id", ("spaceId",)),
        EndpointSpec("GET", "/tw-v2/space/stream-url", ("mediaKey",)),
    )

    async def get_by_id(self, *, space_id: str) -> SpaceResponse:
        """Get Space metadata by Space ID."""
        raw = await self._client._get("/tw-v2/space/by-id", {"spaceId": space_id})
        return SpaceResponse.model_validate(raw)

    async def get_stream_url(self, *, media_key: str) -> SpaceStreamResponse:
        """Get HLS audio stream URL for a Space media key."""
        raw = await self._client._get("/tw-v2/space/stream-url", {"mediaKey": media_key})
        return SpaceStreamResponse.model_validate(raw)

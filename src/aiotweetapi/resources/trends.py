"""Trends resource endpoints."""

from __future__ import annotations

from ..models.trends import TrendLocationsResponse, TrendsResponse
from ._base import BaseResource, EndpointSpec


class TrendsResource(BaseResource):
    """Trending topics and locations."""

    ENDPOINT_SPECS = (
        EndpointSpec("GET", "/tw-v2/trends"),
        EndpointSpec("GET", "/tw-v2/trends/locations"),
    )

    async def get(
        self,
        *,
        country: str | None = None,
        woeid: str | int | None = None,
    ) -> TrendsResponse:
        """Get trending topics by country code or WOEID."""
        raw = await self._client._get(
            "/tw-v2/trends",
            {"country": country, "woeid": str(woeid) if woeid is not None else None},
        )
        return TrendsResponse.model_validate(raw)

    async def get_locations(self) -> TrendLocationsResponse:
        """List available trend locations and WOEIDs."""
        raw = await self._client._get("/tw-v2/trends/locations")
        return TrendLocationsResponse.model_validate(raw)

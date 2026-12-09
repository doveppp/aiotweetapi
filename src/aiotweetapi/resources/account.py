"""Account resource endpoints."""

from __future__ import annotations

from ..models.account import AccountUsageResponse
from ._base import BaseResource, EndpointSpec


class AccountResource(BaseResource):
    """Account quota and usage operations."""

    ENDPOINT_SPECS = (EndpointSpec("GET", "/tw-v2/account/usage"),)

    async def get_usage(self) -> AccountUsageResponse:
        """Retrieve current credit balance, plan, and rate-limit usage."""
        raw = await self._client._get("/tw-v2/account/usage")
        return AccountUsageResponse.model_validate(raw)

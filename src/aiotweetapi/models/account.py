"""Account usage models."""

from __future__ import annotations

from typing import Any

from .common import DataResponse, TweetAPIModel


class AccountUsageData(TweetAPIModel):
    """Credit balance, plan, PAYG, and rate-limit quota details."""

    available_units: int = 0
    plan: dict[str, Any] | None = None
    payg: dict[str, Any] | None = None
    rate_limit: dict[str, Any] | None = None
    api_key: dict[str, Any] | None = None


class AccountUsageResponse(DataResponse[AccountUsageData]):
    """Response for ``account.get_usage``."""

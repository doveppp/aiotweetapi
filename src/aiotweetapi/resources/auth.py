"""Authentication resource endpoints."""

from __future__ import annotations

from ..models.auth import LoginResponse
from ._base import BaseResource, EndpointSpec


class AuthResource(BaseResource):
    """Credential-based authentication operations."""

    ENDPOINT_SPECS = (EndpointSpec("POST", "/tw-v2/auth/login"),)

    async def login(
        self,
        *,
        username: str,
        password: str,
        proxy: str,
        country: str,
        two_factor_secret: str | None = None,
    ) -> LoginResponse:
        """Log in to X with credentials and return session cookies."""
        raw = await self._client._post(
            "/tw-v2/auth/login",
            {
                "username": username,
                "password": password,
                "twoFactorSecret": two_factor_secret,
                "proxy": proxy,
                "country": country,
            },
            read=False,
        )
        return LoginResponse.model_validate(raw)

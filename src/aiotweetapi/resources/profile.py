"""Profile management resource endpoints."""

from __future__ import annotations

from ..models.requests import InputPayload
from ..models.user import PrivacyResponse, UsernameResponse, UserResponse
from ._base import BaseResource, EndpointSpec, dump_input


class ProfileResource(BaseResource):
    """Authenticated account profile updates."""

    ENDPOINT_SPECS = (
        EndpointSpec("POST", "/tw-v2/profile/update"),
        EndpointSpec("POST", "/tw-v2/profile/username"),
        EndpointSpec("POST", "/tw-v2/profile/avatar"),
        EndpointSpec("POST", "/tw-v2/profile/banner"),
        EndpointSpec("POST", "/tw-v2/profile/remove-banner"),
        EndpointSpec("POST", "/tw-v2/profile/privacy"),
    )

    async def update(
        self,
        *,
        auth_token: str,
        name: str | None = None,
        bio: str | None = None,
        location: str | None = None,
        website: str | None = None,
        proxy: str | None = None,
    ) -> UserResponse:
        raw = await self._client._post(
            "/tw-v2/profile/update",
            {
                "authToken": auth_token,
                "name": name,
                "bio": bio,
                "location": location,
                "website": website,
                "proxy": proxy,
            },
            read=False,
        )
        return UserResponse.model_validate(raw)

    async def update_username(
        self,
        *,
        auth_token: str,
        password: str,
        username: str,
        proxy: str | None = None,
    ) -> UsernameResponse:
        raw = await self._client._post(
            "/tw-v2/profile/username",
            {
                "authToken": auth_token,
                "password": password,
                "username": username,
                "proxy": proxy,
            },
            read=False,
        )
        return UsernameResponse.model_validate(raw)

    async def avatar(
        self,
        *,
        auth_token: str,
        media: InputPayload,
        proxy: str | None = None,
    ) -> UserResponse:
        raw = await self._client._post(
            "/tw-v2/profile/avatar",
            {
                "authToken": auth_token,
                "media": dump_input(media),
                "proxy": proxy,
            },
            read=False,
            upload=True,
        )
        return UserResponse.model_validate(raw)

    async def banner(
        self,
        *,
        auth_token: str,
        media: InputPayload,
        proxy: str | None = None,
    ) -> UserResponse:
        raw = await self._client._post(
            "/tw-v2/profile/banner",
            {
                "authToken": auth_token,
                "media": dump_input(media),
                "proxy": proxy,
            },
            read=False,
            upload=True,
        )
        return UserResponse.model_validate(raw)

    async def remove_banner(
        self,
        *,
        auth_token: str,
        proxy: str | None = None,
    ) -> UserResponse:
        raw = await self._client._post(
            "/tw-v2/profile/remove-banner",
            {"authToken": auth_token, "proxy": proxy},
            read=False,
        )
        return UserResponse.model_validate(raw)

    async def set_privacy(
        self,
        *,
        auth_token: str,
        is_private: bool,
        proxy: str | None = None,
    ) -> PrivacyResponse:
        raw = await self._client._post(
            "/tw-v2/profile/privacy",
            {"authToken": auth_token, "isPrivate": is_private, "proxy": proxy},
            read=False,
        )
        return PrivacyResponse.model_validate(raw)

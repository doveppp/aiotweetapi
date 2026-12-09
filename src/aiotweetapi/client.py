"""Asynchronous TweetAPI v2 client."""

from __future__ import annotations

import asyncio
import random
import time
from typing import Any, Self

import httpx2

from .errors import (
    NON_RETRYABLE_CODES,
    NetworkError,
    RateLimitError,
    TweetAPIError,
    parse_retry_after,
    raise_for_error_response,
)
from .models.common import RateLimitInfo
from .resources import (
    AccountResource,
    AuthResource,
    BaseResource,
    CommunityResource,
    ExploreResource,
    InteractionResource,
    ListResource,
    PostResource,
    ProfileResource,
    SpaceResource,
    TrendsResource,
    TweetResource,
    UnencryptedDMResource,
    UserResource,
    XChatResource,
)


def _resolve_timeout(
    timeout: float | tuple[float, float] | httpx2.Timeout | None,
    connect_timeout: float | None,
    read_timeout: float | None,
    media_timeout: float | None,
) -> tuple[httpx2.Timeout, httpx2.Timeout]:
    if isinstance(timeout, httpx2.Timeout):
        base_timeout = timeout
        connect = timeout.connect if timeout.connect is not None else 10.0
        read = timeout.read
    elif isinstance(timeout, tuple):
        connect, read = timeout
        base_timeout = httpx2.Timeout(read, connect=connect)
    elif timeout is not None:
        connect = read = float(timeout)
        base_timeout = httpx2.Timeout(timeout)
    else:
        connect = connect_timeout if connect_timeout is not None else 10.0
        read = read_timeout if read_timeout is not None else 30.0
        base_timeout = httpx2.Timeout(read, connect=connect)

    if media_timeout is not None:
        effective_media_read: float | None = media_timeout
    elif read is None:
        effective_media_read = None
    else:
        effective_media_read = max(120.0, read)

    media_httpx_timeout = httpx2.Timeout(effective_media_read, connect=connect)
    return base_timeout, media_httpx_timeout


def _parse_int_header(headers: httpx2.Headers, name: str) -> int | None:
    raw = headers.get(name)
    if raw is None:
        return None
    val = raw.strip()
    return int(val) if val.isascii() and val.isdigit() else None


class AsyncTweetAPI:
    """Asynchronous client for TweetAPI v2 (``https://api.tweetapi.com``)."""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = "https://api.tweetapi.com",
        timeout: float | tuple[float, float] | httpx2.Timeout | None = None,
        connect_timeout: float | None = None,
        read_timeout: float | None = None,
        media_timeout: float | None = None,
        max_retries: int = 3,
        backoff_multiplier: float = 2.0,
        initial_retry_delay: float = 1.0,
        max_retry_delay: float = 30.0,
        http_client: httpx2.AsyncClient | None = None,
    ) -> None:
        if not api_key:
            raise ValueError("AsyncTweetAPI: api_key is required")

        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout, self._media_timeout = _resolve_timeout(
            timeout, connect_timeout, read_timeout, media_timeout
        )
        self._max_retries = max_retries
        self._backoff_multiplier = backoff_multiplier
        self._initial_retry_delay = initial_retry_delay
        self._max_retry_delay = max_retry_delay
        self._rate_limit_info: RateLimitInfo | None = None

        self._owns_client = http_client is None
        self._client = (
            http_client
            if http_client is not None
            else httpx2.AsyncClient(base_url=self._base_url, timeout=self._timeout)
        )

        self.user = UserResource(self)
        self.tweet = TweetResource(self)
        self.post = PostResource(self)
        self.interaction = InteractionResource(self)
        self.list = ListResource(self)
        self.profile = ProfileResource(self)
        self.community = CommunityResource(self)
        self.space = SpaceResource(self)
        self.explore = ExploreResource(self)
        self.trends = TrendsResource(self)
        self.auth = AuthResource(self)
        self.xchat = XChatResource(self)
        self.dm = UnencryptedDMResource(self)
        self.account = AccountResource(self)

    def _resources(self) -> tuple[BaseResource, ...]:
        return (
            self.user,
            self.tweet,
            self.post,
            self.interaction,
            self.list,
            self.profile,
            self.community,
            self.space,
            self.explore,
            self.trends,
            self.auth,
            self.xchat,
            self.dm,
            self.account,
        )

    def __repr__(self) -> str:
        return f"AsyncTweetAPI(base_url={self._base_url!r}, api_key='***')"

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        """Close the underlying HTTP client if owned by this SDK instance."""
        if self._owns_client:
            await self._client.aclose()

    @property
    def rate_limit_info(self) -> RateLimitInfo | None:
        """Latest rate-limit header metadata observed from API responses."""
        return self._rate_limit_info

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        clean_params = {k: v for k, v in params.items() if v is not None} if params else None
        return await self._request("GET", path, params=clean_params, read=True)

    async def _post(
        self,
        path: str,
        body: dict[str, Any] | None = None,
        *,
        retry: bool = True,
        read: bool = False,
        upload: bool = False,
    ) -> Any:
        clean_body = {k: v for k, v in body.items() if v is not None} if body else None
        return await self._request(
            "POST",
            path,
            json=clean_body,
            retry=retry,
            read=read,
            upload=upload,
        )

    def _update_rate_limit_info(self, response: httpx2.Response) -> None:
        headers = response.headers
        limit = _parse_int_header(headers, "x-ratelimit-limit")
        remaining = _parse_int_header(headers, "x-ratelimit-remaining")
        reset = _parse_int_header(headers, "x-ratelimit-reset")
        retry_after = parse_retry_after(headers.get("retry-after"))
        if any(v is not None for v in (limit, remaining, reset, retry_after)):
            self._rate_limit_info = RateLimitInfo(
                limit=limit,
                remaining=remaining,
                reset=reset,
                retry_after=retry_after,
                timestamp=time.time(),
            )

    def _is_retryable(self, error: TweetAPIError, *, read: bool) -> bool:
        if error.code in NON_RETRYABLE_CODES:
            return False
        if error.status_code in (429, 503) and "retryAfter" in (error.details or {}):
            return True
        if not read:
            return False
        if isinstance(error, NetworkError):
            return True
        return error.status_code == 429 or error.status_code >= 500

    def _calculate_retry_delay(self, error: TweetAPIError | None, attempt: int) -> float:
        retry_after: int | float | None = None
        if isinstance(error, RateLimitError):
            retry_after = error.retry_after
        elif error is not None and error.details:
            val = error.details.get("retryAfter")
            if isinstance(val, (int, float)):
                retry_after = val

        if retry_after is not None and retry_after > 0:
            return min(float(retry_after), self._max_retry_delay)

        base = self._initial_retry_delay * (self._backoff_multiplier**attempt)
        capped = min(base, self._max_retry_delay)
        return capped * (1.0 + random.uniform(0.0, 0.25))

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
        retry: bool = True,
        read: bool = False,
        upload: bool = False,
    ) -> Any:
        url = f"{self._base_url}{path}"
        headers = {"X-API-Key": self._api_key}
        timeout = self._media_timeout if upload else self._timeout
        max_retries = self._max_retries if retry else 0
        last_error: TweetAPIError | None = None

        for attempt in range(max_retries + 1):
            try:
                response = await self._client.request(
                    method,
                    url,
                    params=params,
                    json=json,
                    headers=headers,
                    timeout=timeout,
                )
            except httpx2.TimeoutException as exc:
                last_error = NetworkError(f"Request timed out: {exc}", cause=exc)
                if attempt < max_retries and self._is_retryable(last_error, read=read):
                    await asyncio.sleep(self._calculate_retry_delay(last_error, attempt))
                    continue
                raise last_error from exc
            except httpx2.HTTPError as exc:
                last_error = NetworkError(f"Network error: {exc}", cause=exc)
                if attempt < max_retries and self._is_retryable(last_error, read=read):
                    await asyncio.sleep(self._calculate_retry_delay(last_error, attempt))
                    continue
                raise last_error from exc

            self._update_rate_limit_info(response)

            if response.is_error:
                try:
                    raise_for_error_response(response)
                except TweetAPIError as err:
                    last_error = err
                    if attempt < max_retries and self._is_retryable(err, read=read):
                        await asyncio.sleep(self._calculate_retry_delay(err, attempt))
                        continue
                    raise

            return response.json()

        if last_error is not None:  # pragma: no cover
            raise last_error
        raise RuntimeError("Unreachable retry loop termination")  # pragma: no cover

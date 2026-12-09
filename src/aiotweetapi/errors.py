"""Error codes and exception hierarchy for aiotweetapi."""

from __future__ import annotations

from enum import StrEnum
from typing import Any, NoReturn

import httpx2


class ErrorCode(StrEnum):
    """Error codes returned by TweetAPI v2 in ``TweetAPIError.code``."""

    RATE_LIMITED = "RATE_LIMITED"
    QUOTA_EXHAUSTED = "QUOTA_EXHAUSTED"
    SUBSCRIPTION_INACTIVE = "SUBSCRIPTION_INACTIVE"
    API_KEY_RATE_LIMITED = "API_KEY_RATE_LIMITED"
    API_KEY_QUOTA_EXHAUSTED = "API_KEY_QUOTA_EXHAUSTED"
    ACCOUNT_SUSPENDED = "ACCOUNT_SUSPENDED"
    ACCOUNT_LOCKED = "ACCOUNT_LOCKED"
    PROXY_ERROR = "PROXY_ERROR"
    PROXY_TIMEOUT = "PROXY_TIMEOUT"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    TWO_FACTOR_REQUIRED = "TWO_FACTOR_REQUIRED"
    INVALID_TWO_FACTOR_CODE = "INVALID_TWO_FACTOR_CODE"
    EMAIL_VERIFICATION_REQUIRED = "EMAIL_VERIFICATION_REQUIRED"
    LOGIN_STEP_UNSUPPORTED = "LOGIN_STEP_UNSUPPORTED"
    LOGIN_RUNTIME_UNAVAILABLE = "LOGIN_RUNTIME_UNAVAILABLE"
    CONNECTION_ERROR = "CONNECTION_ERROR"
    UNKNOWN_ERROR = "UNKNOWN_ERROR"


NON_RETRYABLE_CODES: frozenset[str] = frozenset(
    {
        ErrorCode.QUOTA_EXHAUSTED,
        ErrorCode.SUBSCRIPTION_INACTIVE,
        ErrorCode.API_KEY_QUOTA_EXHAUSTED,
        ErrorCode.PROXY_ERROR,
        ErrorCode.PROXY_TIMEOUT,
        ErrorCode.LOGIN_STEP_UNSUPPORTED,
    }
)


class TweetAPIError(Exception):
    """Base exception for all TweetAPI errors."""

    def __init__(
        self,
        message: str,
        code: str = ErrorCode.UNKNOWN_ERROR,
        status_code: int = 0,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details

    def __str__(self) -> str:
        return f"[{self.code}] {self.message}"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(code={self.code!r}, "
            f"status_code={self.status_code}, message={self.message!r})"
        )


class AuthenticationError(TweetAPIError):
    """Raised when the API key or auth token is invalid or missing (HTTP 401)."""

    def __init__(
        self,
        message: str,
        code: str = ErrorCode.UNKNOWN_ERROR,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, code, 401, details)


class ForbiddenError(TweetAPIError):
    """Raised when the request is forbidden (HTTP 403)."""

    def __init__(
        self,
        message: str,
        code: str = ErrorCode.UNKNOWN_ERROR,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, code, 403, details)


class NotFoundError(TweetAPIError):
    """Raised when the requested resource is not found (HTTP 404)."""

    def __init__(
        self,
        message: str,
        code: str = ErrorCode.UNKNOWN_ERROR,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, code, 404, details)


class ValidationError(TweetAPIError):
    """Raised when request parameters are invalid (HTTP 400 / 422)."""

    def __init__(
        self,
        message: str,
        code: str = ErrorCode.UNKNOWN_ERROR,
        details: dict[str, Any] | None = None,
        *,
        status_code: int = 400,
    ) -> None:
        super().__init__(message, code, status_code, details)


class RateLimitError(TweetAPIError):
    """Raised on HTTP 429 rate limit or quota errors."""

    def __init__(
        self,
        message: str,
        code: str = ErrorCode.UNKNOWN_ERROR,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, code, 429, details)
        raw_retry = (details or {}).get("retryAfter", 60)
        self.retry_after: int = int(raw_retry) if isinstance(raw_retry, (int, float)) else 60


class ServerError(TweetAPIError):
    """Raised on HTTP 5xx server or upstream proxy errors."""

    def __init__(
        self,
        message: str,
        code: str = ErrorCode.UNKNOWN_ERROR,
        status_code: int = 500,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, code, status_code, details)


class NetworkError(TweetAPIError):
    """Raised when no HTTP response is received (timeout, DNS, connection failure)."""

    def __init__(self, message: str, cause: Exception | None = None) -> None:
        super().__init__(message, ErrorCode.CONNECTION_ERROR, 0, None)
        self.__cause__ = cause


def parse_retry_after(value: str | None) -> int | None:
    """Parse ``Retry-After`` delta-seconds header; return ``None`` if absent or invalid."""
    seconds = (value or "").strip()
    return int(seconds) if seconds.isascii() and seconds.isdigit() else None


def raise_for_error_response(response: httpx2.Response) -> NoReturn:
    """Parse an error HTTP response and raise the matching ``TweetAPIError`` subclass."""
    body: Any = None
    try:
        body = response.json()
    except ValueError:
        body = None

    code: str = ErrorCode.UNKNOWN_ERROR
    message = f"HTTP {response.status_code}"
    details: dict[str, Any] | None = None

    if isinstance(body, dict) and isinstance(body.get("error"), dict):
        err = body["error"]
        if isinstance(err.get("code"), str):
            code = err["code"]
        if isinstance(err.get("message"), str):
            message = err["message"]
        if isinstance(err.get("details"), dict):
            details = dict(err["details"])
    elif isinstance(body, dict):
        if isinstance(body.get("message"), str):
            message = body["message"]
        if isinstance(body.get("code"), str):
            code = body["code"]
        if isinstance(body.get("details"), dict):
            details = dict(body["details"])

    retry_after = parse_retry_after(response.headers.get("Retry-After"))
    if retry_after is not None and "retryAfter" not in (details or {}):
        details = {**(details or {}), "retryAfter": retry_after}

    status = response.status_code
    if status in (400, 422):
        raise ValidationError(message, code, details, status_code=status)
    if status == 401:
        raise AuthenticationError(message, code, details)
    if status == 403:
        raise ForbiddenError(message, code, details)
    if status == 404:
        raise NotFoundError(message, code, details)
    if status == 429:
        raise RateLimitError(message, code, details)
    if status >= 500:
        raise ServerError(message, code, status, details)
    raise TweetAPIError(message, code, status, details)

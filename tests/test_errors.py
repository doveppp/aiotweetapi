from __future__ import annotations

import httpx2
import pytest

from aiotweetapi.errors import (
    NON_RETRYABLE_CODES,
    AuthenticationError,
    ErrorCode,
    ForbiddenError,
    NetworkError,
    NotFoundError,
    RateLimitError,
    ServerError,
    TweetAPIError,
    ValidationError,
    parse_retry_after,
    raise_for_error_response,
)


def test_parse_retry_after() -> None:
    assert parse_retry_after("15") == 15
    assert parse_retry_after(" 0 ") == 0
    assert parse_retry_after("-5") is None
    assert parse_retry_after("Wed, 21 Oct 2015 07:28:00 GMT") is None
    assert parse_retry_after(None) is None


def test_flat_tw_v2_rate_limit_error() -> None:
    resp = httpx2.Response(
        429,
        json={"statusCode": 429, "message": "Too many requests", "code": "RATE_LIMITED"},
        headers={"Retry-After": "12"},
    )
    with pytest.raises(RateLimitError) as exc_info:
        raise_for_error_response(resp)
    err = exc_info.value
    assert err.code == ErrorCode.RATE_LIMITED
    assert err.status_code == 429
    assert err.retry_after == 12
    assert err.details == {"retryAfter": 12}


def test_rate_limit_defaults_to_60_without_header() -> None:
    resp = httpx2.Response(
        429,
        json={"statusCode": 429, "message": "Quota exceeded", "code": "QUOTA_EXHAUSTED"},
    )
    with pytest.raises(RateLimitError) as exc_info:
        raise_for_error_response(resp)
    assert exc_info.value.code == ErrorCode.QUOTA_EXHAUSTED
    assert exc_info.value.retry_after == 60
    assert exc_info.value.code in NON_RETRYABLE_CODES


@pytest.mark.parametrize(
    ("status", "payload", "expected_cls", "expected_code"),
    [
        (
            400,
            {"statusCode": 400, "message": "Bad param"},
            ValidationError,
            ErrorCode.UNKNOWN_ERROR,
        ),
        (
            422,
            {"error": {"code": "INVALID_CREDENTIALS", "message": "Bad login", "details": {"x": 1}}},
            ValidationError,
            ErrorCode.INVALID_CREDENTIALS,
        ),
        (
            401,
            {"statusCode": 401, "message": "Unauthorized"},
            AuthenticationError,
            ErrorCode.UNKNOWN_ERROR,
        ),
        (
            403,
            {"statusCode": 403, "message": "Suspended", "code": "ACCOUNT_SUSPENDED"},
            ForbiddenError,
            ErrorCode.ACCOUNT_SUSPENDED,
        ),
        (404, {"statusCode": 404, "message": "Not found"}, NotFoundError, ErrorCode.UNKNOWN_ERROR),
        (
            502,
            {"statusCode": 502, "message": "Proxy down", "code": "PROXY_ERROR"},
            ServerError,
            ErrorCode.PROXY_ERROR,
        ),
        (418, b"not-json", TweetAPIError, ErrorCode.UNKNOWN_ERROR),
    ],
)
def test_status_class_mapping(
    status: int,
    payload: dict[str, object] | bytes,
    expected_cls: type[TweetAPIError],
    expected_code: ErrorCode,
) -> None:
    if isinstance(payload, bytes):
        resp = httpx2.Response(status, content=payload)
    else:
        resp = httpx2.Response(status, json=payload)

    with pytest.raises(expected_cls) as exc_info:
        raise_for_error_response(resp)
    assert exc_info.value.code == expected_code
    assert exc_info.value.status_code == status


def test_network_error_preserves_cause() -> None:
    cause = RuntimeError("socket closed")
    err = NetworkError("Network failure", cause=cause)
    assert err.code == ErrorCode.CONNECTION_ERROR
    assert err.status_code == 0
    assert err.__cause__ is cause

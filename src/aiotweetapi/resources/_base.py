"""Base resource utilities and OpenAPI endpoint registry types."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, ClassVar, NamedTuple

from pydantic import BaseModel

if TYPE_CHECKING:
    from aiotweetapi.client import AsyncTweetAPI


class EndpointSpec(NamedTuple):
    """Registered HTTP endpoint metadata for OpenAPI contract verification."""

    method: str
    path: str
    required_params: tuple[str, ...] = ()


def join_csv(value: str | Sequence[str]) -> str:
    """Normalize a string or sequence of strings into a comma-separated string."""
    if isinstance(value, str):
        return value
    return ",".join(value)


def dump_input(value: BaseModel | dict[str, Any] | None) -> dict[str, Any] | None:
    """Serialize a structured request model or dict to a camelCase dict."""
    if value is None:
        return None
    if isinstance(value, BaseModel):
        return value.model_dump(by_alias=True, exclude_none=True)
    return {k: v for k, v in value.items() if v is not None}


class BaseResource:
    """Base class for all TweetAPI resource namespaces."""

    ENDPOINT_SPECS: ClassVar[tuple[EndpointSpec, ...]] = ()

    def __init__(self, client: AsyncTweetAPI) -> None:
        self._client = client

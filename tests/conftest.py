"""Shared pytest fixtures for aiotweetapi tests."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import httpx2
import pytest


@pytest.fixture
def mock_client_factory() -> Callable[[Any], httpx2.AsyncClient]:
    """Return a factory creating an httpx2.AsyncClient backed by MockTransport."""

    def _factory(handler: Any) -> httpx2.AsyncClient:
        return httpx2.AsyncClient(transport=httpx2.MockTransport(handler))

    return _factory

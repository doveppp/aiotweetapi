"""Async cursor pagination helpers."""

from __future__ import annotations

from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Any, TypeVar

PageT = TypeVar("PageT")


def _extract_items(page: Any) -> list[Any]:
    if isinstance(page, dict):
        for key in ("data", "messages", "conversations"):
            val = page.get(key)
            if isinstance(val, list):
                return val
        return []

    for attr in ("data", "messages", "conversations"):
        val = getattr(page, attr, None)
        if isinstance(val, list):
            return val
    return []


def _extract_next_cursor(page: Any) -> str | None:
    if isinstance(page, dict):
        if page.get("hasMore") is False or page.get("has_more") is False:
            return None
        pag = page.get("pagination")
        if isinstance(pag, dict):
            return pag.get("nextCursor") or pag.get("next_cursor")
        return page.get("nextCursor") or page.get("next_cursor") or page.get("cursor")

    has_more = getattr(page, "has_more", None)
    if has_more is False:
        return None

    pagination = getattr(page, "pagination", None)
    if pagination is not None:
        next_cursor = getattr(pagination, "next_cursor", None)
        return str(next_cursor) if next_cursor else None

    for attr in ("next_cursor", "cursor"):
        val = getattr(page, attr, None)
        if val:
            return str(val)
    return None


async def paginate_pages(
    fetcher: Callable[[str | None], Awaitable[PageT]],
    *,
    max_pages: int | None = None,
    max_empty_pages: int = 1,
) -> AsyncIterator[PageT]:
    """Yield response pages while tracking cursors and consecutive empty pages.

    When a page returns no items but still provides a new cursor, it retries up to
    ``max_empty_pages`` consecutive times (default ``1``) before stopping.
    """
    cursor: str | None = None
    page_count = 0
    consecutive_empty = 0

    while True:
        page = await fetcher(cursor)
        yield page
        page_count += 1

        if max_pages is not None and page_count >= max_pages:
            break

        items = _extract_items(page)
        if items:
            consecutive_empty = 0
        else:
            consecutive_empty += 1
            if consecutive_empty > max_empty_pages:
                break

        next_cursor = _extract_next_cursor(page)
        if not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor


async def paginate(
    fetcher: Callable[[str | None], Awaitable[Any]],
    *,
    max_pages: int | None = None,
    max_empty_pages: int = 1,
) -> AsyncIterator[Any]:
    """Yield individual items across cursor-paginated pages."""
    async for page in paginate_pages(
        fetcher,
        max_pages=max_pages,
        max_empty_pages=max_empty_pages,
    ):
        for item in _extract_items(page):
            yield item

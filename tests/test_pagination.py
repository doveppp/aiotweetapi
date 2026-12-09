from __future__ import annotations

from aiotweetapi.models import (
    CommunitySearchResponse,
    CommunitySearchResult,
    DmConversationResponse,
    PageResponse,
    Pagination,
    XChatHistoryResponse,
)
from aiotweetapi.pagination import paginate, paginate_pages


async def test_empty_page_retries_once_and_stops_on_second_empty() -> None:
    cursors_seen: list[str | None] = []

    async def fetcher(cursor: str | None) -> PageResponse[str]:
        cursors_seen.append(cursor)
        if cursor is None:
            return PageResponse(data=[], pagination=Pagination(next_cursor="c1"))
        return PageResponse(data=[], pagination=Pagination(next_cursor="c2"))

    items = [item async for item in paginate(fetcher)]
    assert items == []
    assert cursors_seen == [None, "c1"]


async def test_empty_page_recovers_and_resets_counter() -> None:
    pages = {
        None: PageResponse(data=[], pagination=Pagination(next_cursor="c1")),
        "c1": PageResponse(data=["u1"], pagination=Pagination(next_cursor="c2")),
        "c2": PageResponse(data=[], pagination=Pagination(next_cursor="c3")),
        "c3": PageResponse(data=["u2"], pagination=Pagination(next_cursor=None)),
    }
    items = [item async for item in paginate(lambda c: _async_return(pages[c]))]
    assert items == ["u1", "u2"]


async def _async_return(val):  # type: ignore[no-untyped-def]
    return val


async def test_max_empty_pages_zero_and_stuck_cursor_guard() -> None:
    seen_zero: list[str | None] = []

    async def empty_first(cursor: str | None) -> PageResponse[str]:
        seen_zero.append(cursor)
        return PageResponse(data=[], pagination=Pagination(next_cursor="c1"))

    pages_zero = [p async for p in paginate_pages(empty_first, max_empty_pages=0)]
    assert len(pages_zero) == 1
    assert seen_zero == [None]

    seen_stuck: list[str | None] = []

    async def stuck(cursor: str | None) -> PageResponse[str]:
        seen_stuck.append(cursor)
        if cursor is None:
            return PageResponse(data=["a"], pagination=Pagination(next_cursor="same"))
        return PageResponse(data=["b"], pagination=Pagination(next_cursor="same"))

    items = [i async for i in paginate(stuck)]
    assert items == ["a", "b"]
    assert seen_stuck == [None, "same"]


async def test_all_cursor_envelopes_and_max_pages() -> None:
    async def comm_fetcher(cursor: str | None) -> CommunitySearchResponse:
        if cursor is None:
            return CommunitySearchResponse(
                data=[CommunitySearchResult(id="1", name="c1")],
                next_cursor="n1",
            )
        return CommunitySearchResponse(
            data=[CommunitySearchResult(id="2", name="c2")],
            next_cursor=None,
        )

    comm_items = [c.id async for c in paginate(comm_fetcher)]
    assert comm_items == ["1", "2"]

    async def dm_fetcher(cursor: str | None) -> DmConversationResponse:
        if cursor is None:
            return DmConversationResponse(messages=[{"id": "m1"}], cursor="d1", has_more=True)
        return DmConversationResponse(messages=[{"id": "m2"}], cursor="d2", has_more=False)

    dm_items = [m["id"] async for m in paginate(dm_fetcher)]
    assert dm_items == ["m1", "m2"]

    async def xchat_fetcher(cursor: str | None) -> XChatHistoryResponse:
        return XChatHistoryResponse(messages=[{"id": "x1"}], has_more=True, next_cursor="x_next")

    limited = [p async for p in paginate_pages(xchat_fetcher, max_pages=1)]
    assert len(limited) == 1

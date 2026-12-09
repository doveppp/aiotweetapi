# aiotweetapi

Asynchronous Python SDK for [TweetAPI v2](https://tweetapi.com/docs/getting-started/overview), built on `httpx2` and `Pydantic v2`.

## Features

- Native `async/await` client (`AsyncTweetAPI`) powered by `httpx2.AsyncClient`
- Full coverage of all 116 documented TweetAPI v2 endpoints across 14 resource namespaces
- Pydantic v2 response & input models with `snake_case` attributes, `camelCase` aliases, and forward-compatible `extra="allow"`
- Async cursor pagination (`paginate`, `paginate_pages`) with empty-page retry (`max_empty_pages=1`) and stuck-cursor protection
- Read/write-aware exponential backoff retries, `Retry-After` capping, non-retryable error guardrails, and dedicated `media_timeout`

## Installation

Requires Python 3.11+.

```bash
uv add aiotweetapi
# or
pip install aiotweetapi
```

## Quickstart

```python
import asyncio
from aiotweetapi import AsyncTweetAPI, paginate


async def main() -> None:
    async with AsyncTweetAPI(api_key="YOUR_API_KEY") as client:
        user = await client.user.get_by_username(username="elonmusk")
        print(user.data.username, user.data.follower_count)

        async for tweet in paginate(
            lambda cursor: client.user.get_tweets(user_id=user.data.id, cursor=cursor),
            max_pages=3,
            max_empty_pages=1,
        ):
            print(tweet.id, tweet.text)


asyncio.run(main())
```

## Custom `httpx2.AsyncClient`

```python
import httpx2
from aiotweetapi import AsyncTweetAPI

http_client = httpx2.AsyncClient(http2=True)
client = AsyncTweetAPI(api_key="YOUR_API_KEY", http_client=http_client)
# Caller-supplied http_client is not closed by `await client.aclose()`
```

## Error Handling

```python
from aiotweetapi import AsyncTweetAPI, ErrorCode, RateLimitError, TweetAPIError

async with AsyncTweetAPI(api_key="YOUR_API_KEY") as client:
    try:
        await client.user.get_by_username(username="elonmusk")
    except RateLimitError as exc:
        if exc.code == ErrorCode.QUOTA_EXHAUSTED:
            print("Quota exhausted")
        else:
            print(f"Rate limited, retry after {exc.retry_after}s")
    except TweetAPIError as exc:
        print(f"API error [{exc.code}] ({exc.status_code}): {exc.message}")
```

## Development

```bash
uv sync
uv run pytest -v
uv run ruff check .
uv run ruff format --check .
uv run mypy src
```

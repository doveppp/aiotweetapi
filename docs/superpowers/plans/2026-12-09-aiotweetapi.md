# aiotweetapi Async Python SDK Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build `aiotweetapi`, a native asynchronous Python SDK for TweetAPI v2 covering all 116 documented endpoints across 14 resource namespaces, with Pydantic v2 models, cursor pagination, retries, and OpenAPI contract verification.

**Architecture:** Layered async SDK built on `httpx2.AsyncClient` and `Pydantic v2`. `AsyncTweetAPI` owns HTTP transport, `X-API-Key` header auth, rate-limit header tracking, and read/write-aware retry backoff; 14 resource classes inherit `BaseResource` and validate responses into `TweetAPIModel` envelopes (`extra="allow"`), while `tests/test_openapi_contract.py` pins 100% coverage against `tests/fixtures/openapi-v2.json`.

**Tech Stack:** Python >= 3.11, `httpx2>=2.18.0`, `pydantic>=2.10.0`, `uv`, `hatchling`, `pytest`, `pytest-asyncio`, `ruff`, `mypy`.

**Spec:** [2026-12-09-aiotweetapi-design.md](file:///home/pzy/work/aiotweetapi/docs/superpowers/specs/2026-12-09-aiotweetapi-design.md)

## Global Constraints

- Python `>= 3.11` (required by `httpx2`).
- Runtime dependencies strictly limited to `httpx2>=2.18.0` and `pydantic>=2.10.0` (standard PyPI).
- Build system: `uv` + `hatchling`, `src/aiotweetapi/` layout, PEP 561 `py.typed`, MIT license.
- Dev/test stack: `pytest`, `pytest-asyncio`, `ruff`, `mypy`; HTTP mocking strictly via `httpx2.MockTransport` (no `respx`).
- All models inherit `TweetAPIModel` (`alias_generator=to_camel`, `populate_by_name=True`, `extra="allow"`).
- All resource methods are `async def` with keyword-only `snake_case` parameters (`*, ...`).
- Never expose `api_key` or `auth_token` in `__repr__`, logs, or exception messages.
- `AsyncTweetAPI` is strictly stateless (`X-API-Key` header only; `auth.login()` does not cache or auto-inject tokens).

## Review Focus

- Empty page returning a new cursor followed by a non-empty page must reset the consecutive-empty counter, while two consecutive empty pages (`max_empty_pages=1`) or a stuck cursor (`next_cursor == cursor`) must terminate pagination cleanly (Task 5).
- Non-idempotent write POST requests (`read=False`) must NOT retry on `NetworkError` or plain `500`, and MUST retry ONLY on `429`/`503` with `Retry-After` (excluding non-retryable codes like `QUOTA_EXHAUSTED` or `PROXY_ERROR`) (Task 4).
- Caller-injected `http_client: httpx2.AsyncClient` must NOT be closed by `AsyncTweetAPI.aclose()` / `async with`, and `repr(client)` must mask `api_key` (Task 4).
- `SearchResponse` polymorphic `data` (`Tweet | User | dict[str, Any]`) and `TweetLookupResponse` `data.tweets` containing `None` slots must parse without `ValidationError`, preserving unknown fields in `model_extra` (Task 3).
- OpenAPI contract test must verify all 116 `(HTTP method, path)` operations in `tests/fixtures/openapi-v2.json` are registered across `AsyncTweetAPI`'s 14 resource modules with zero missing or mismatched routes (Task 9).

---

### Task 1: Project Scaffolding & OpenAPI Snapshot

**Files:**
- Create: `pyproject.toml`
- Create: `src/aiotweetapi/__init__.py`
- Create: `src/aiotweetapi/py.typed`
- Create: `tests/conftest.py`
- Create: `tests/fixtures/openapi-v2.json`

**Interfaces:**
- Produces: `aiotweetapi.__version__ = "0.1.0"`, pinned OpenAPI 3.0.3 snapshot at `tests/fixtures/openapi-v2.json`, shared pytest fixture `mock_transport_factory` in `tests/conftest.py`.

- [ ] **Step 1: Create `pyproject.toml` and `src/aiotweetapi/py.typed` + `src/aiotweetapi/__init__.py`**
  - Configure `hatchling` build backend, `requires-python = ">=3.11"`, dependencies `["httpx2>=2.18.0", "pydantic>=2.10.0"]`, `[dependency-groups] dev = ["pytest>=8.0", "pytest-asyncio>=0.24", "ruff>=0.8", "mypy>=1.13"]`, `[tool.pytest.ini_options] asyncio_mode = "auto"`, `[tool.mypy] python_version = "3.11"` with `plugins = ["pydantic.mypy"]`, and `[tool.ruff] target-version = "py311"`.
  - Stub `src/aiotweetapi/__init__.py` with `__version__ = "0.1.0"` and empty `src/aiotweetapi/py.typed`.

- [ ] **Step 2: Download and pin `tests/fixtures/openapi-v2.json` and create `tests/conftest.py`**
  - Download `https://tweetapi.com/openapi-v2.json` into `tests/fixtures/openapi-v2.json` and verify it parses as JSON with 116 paths/operations.
  - Create `tests/conftest.py` with a helper/fixture building `httpx2.AsyncClient(transport=httpx2.MockTransport(handler))` and a smoke test verifying `aiotweetapi.__version__ == "0.1.0"`.

- [ ] **Step 3: Sync environment and run baseline checks**
  - Run: `uv sync && uv run pytest && uv run ruff check . && uv run mypy src`
  - Expected: 1 smoke test passes, 0 ruff/mypy errors.

- [ ] **Step 4: Commit**
  ```bash
  git add pyproject.toml src/aiotweetapi/__init__.py src/aiotweetapi/py.typed tests/conftest.py tests/fixtures/openapi-v2.json
  git commit -m "chore: scaffold project and pin OpenAPI v2 spec"
  ```

---

### Task 2: Error Codes & Exception Hierarchy

**Files:**
- Create: `src/aiotweetapi/errors.py`
- Test: `tests/test_errors.py`

**Interfaces:**
- Produces:
  - `ErrorCode(StrEnum)` with all 17 codes (`RATE_LIMITED`, `QUOTA_EXHAUSTED`, `SUBSCRIPTION_INACTIVE`, `API_KEY_RATE_LIMITED`, `API_KEY_QUOTA_EXHAUSTED`, `ACCOUNT_SUSPENDED`, `ACCOUNT_LOCKED`, `PROXY_ERROR`, `PROXY_TIMEOUT`, `INVALID_CREDENTIALS`, `TWO_FACTOR_REQUIRED`, `INVALID_TWO_FACTOR_CODE`, `EMAIL_VERIFICATION_REQUIRED`, `LOGIN_STEP_UNSUPPORTED`, `LOGIN_RUNTIME_UNAVAILABLE`, `CONNECTION_ERROR`, `UNKNOWN_ERROR`)
  - `NON_RETRYABLE_CODES: frozenset[str]` (`QUOTA_EXHAUSTED`, `SUBSCRIPTION_INACTIVE`, `API_KEY_QUOTA_EXHAUSTED`, `PROXY_ERROR`, `PROXY_TIMEOUT`, `LOGIN_STEP_UNSUPPORTED`)
  - `TweetAPIError(message: str, code: str, status_code: int, details: dict[str, Any] | None = None)`
  - Subclasses: `AuthenticationError` (401), `ForbiddenError` (403), `NotFoundError` (404), `ValidationError` (400/422), `RateLimitError` (429, `.retry_after: int` defaulting to `60`), `ServerError` (5xx), `NetworkError(message: str, cause: Exception | None = None)` (`status_code=0`, `code=ErrorCode.CONNECTION_ERROR`)
  - `parse_retry_after(value: str | None) -> int | None`
  - `raise_for_error_response(response: httpx2.Response) -> NoReturn`

- [ ] **Step 1: Write failing tests in `tests/test_errors.py`**
  ```python
  def test_flat_tw_v2_error_mapping_and_retry_after():
      resp = httpx2.Response(
          429,
          json={"statusCode": 429, "message": "Too many requests", "code": "RATE_LIMITED"},
          headers={"Retry-After": "12"},
      )
      with pytest.raises(RateLimitError) as exc_info:
          raise_for_error_response(resp)
      assert exc_info.value.code == ErrorCode.RATE_LIMITED
      assert exc_info.value.retry_after == 12


  def test_nested_error_envelope_and_status_classes():
      # 400/422 -> ValidationError, 401 -> AuthenticationError, 403 -> ForbiddenError,
      # 404 -> NotFoundError, 502 with PROXY_ERROR -> ServerError, non-JSON -> fallback message
      ...
  ```

- [ ] **Step 2: Run test to verify it fails**
  - Run: `uv run pytest tests/test_errors.py -v`
  - Expected: FAIL with `ModuleNotFoundError: No module named 'aiotweetapi.errors'`.

- [ ] **Step 3: Implement `src/aiotweetapi/errors.py`**
  - Implement `ErrorCode`, `NON_RETRYABLE_CODES`, all exception classes, `parse_retry_after()` (ASCII positive digits only), and `raise_for_error_response()` (supporting both flat `/tw-v2` and nested `{"error": ...}` envelopes, injecting `retryAfter` into `details`).

- [ ] **Step 4: Run tests and static checks**
  - Run: `uv run pytest tests/test_errors.py -v && uv run ruff check src/aiotweetapi/errors.py tests/test_errors.py && uv run mypy src`
  - Expected: PASS.

- [ ] **Step 5: Commit**
  ```bash
  git add src/aiotweetapi/errors.py tests/test_errors.py
  git commit -m "feat: add error codes and exception hierarchy"
  ```

---

### Task 3: Pydantic v2 Models (Core, Requests, All Domain Envelopes)

**Files:**
- Create: `src/aiotweetapi/models/__init__.py`
- Create: `src/aiotweetapi/models/common.py`
- Create: `src/aiotweetapi/models/requests.py`
- Create: `src/aiotweetapi/models/user.py`
- Create: `src/aiotweetapi/models/tweet.py`
- Create: `src/aiotweetapi/models/community.py`
- Create: `src/aiotweetapi/models/list_.py`
- Create: `src/aiotweetapi/models/space.py`
- Create: `src/aiotweetapi/models/trends.py`
- Create: `src/aiotweetapi/models/dm.py`
- Create: `src/aiotweetapi/models/xchat.py`
- Create: `src/aiotweetapi/models/account.py`
- Create: `src/aiotweetapi/models/auth.py`
- Test: `tests/test_models.py`

**Interfaces:**
- Produces:
  - `TweetAPIModel` (`alias_generator=to_camel`, `populate_by_name=True`, `extra="allow"`)
  - `Pagination`, `RateLimitInfo`, `DataResponse[T]`, `PageResponse[T]`, `IdPageResponse`, `ActionData`, `ActionResponse`, `FlexibleDataResponse`, `NotificationPageResponse`
  - `User`, `BioUrl`, `UserResponse`, `UserArrayResponse`, `UserPageResponse`, `RelationshipData`, `RelationshipResponse`, `AboutAccountData`, `AboutAccountResponse`, `UsernameData`, `UsernameResponse`, `PrivacyData`, `PrivacyResponse`
  - `Tweet`, `Media`, `Place`, `Card`, `CardBindingValue`, `TweetEntities`, `TweetPoll`, `NoteTweet`, `EditControl`, `Article`, `TweetDetailsData`, `TweetDetailsResponse`, `TweetLookupData`, `TweetLookupResponse`, `TweetPageResponse`, `SearchResponse`, `RawTranslationResponse`, `UploadMediaData`, `UploadMediaResponse`, `MediaStatusData`, `MediaStatusResponse`
  - `Community`, `CommunityMember`, `CommunitySearchResult`, `CommunityResponse`, `CommunityMemberPageResponse`, `CommunitySearchResponse`
  - `TwitterList`, `ListResponse`, `ListPageResponse`
  - `Space`, `SpaceResponse`, `SpaceStreamData`, `SpaceStreamResponse`
  - `Trend`, `TrendLocation`, `TrendsResponse`, `TrendLocationsResponse`
  - `DmSendResponse`, `DmPermissionsResponse`, `DmConversationResponse`, `DmInboxResponse`, `DmTimelineResponse`, `DmUpdatesResponse`
  - `XChatSetupResponse`, `XChatConversationsResponse`, `XChatSendResponse`, `XChatHistoryResponse`, `XChatCanDmResponse`
  - `AccountUsageData`, `AccountUsageResponse`, `LoginData`, `LoginResponse`
  - Request inputs (`requests.py`): `PollInput`, `ReplyOptionInput`, `TweetMediaInput`, `UploadMediaInput`, `ProfileMediaInput`, `DmMediaInput`

- [ ] **Step 1: Write failing tests in `tests/test_models.py`**
  ```python
  def test_camel_to_snake_and_extra_allow():
      user = User.model_validate(
          {
              "id": "44196397",
              "username": "elonmusk",
              "followerCount": 200000000,
              "futureUpstreamField": {"nested": True},
          }
      )
      assert user.follower_count == 200000000
      assert user.model_extra == {"futureUpstreamField": {"nested": True}}


  def test_search_response_polymorphic_and_tweet_lookup_null_slots():
      search = SearchResponse.model_validate(
          {
              "data": [
                  {"id": "1", "text": "hello", "author": {"id": "2", "username": "a"}},
                  {"id": "3", "username": "bob", "followerCount": 10},
                  {"unexpectedShape": 42},
              ],
              "pagination": {"nextCursor": "c2", "prevCursor": None},
          }
      )
      assert isinstance(search.data[0], Tweet)
      assert isinstance(search.data[1], User)
      assert isinstance(search.data[2], dict)

      lookup = TweetLookupResponse.model_validate(
          {"data": {"tweets": [None, {"id": "9", "text": "ok"}]}}
      )
      assert lookup.data.tweets[0] is None
      assert isinstance(lookup.data.tweets[1], Tweet)
  ```

- [ ] **Step 2: Run test to verify it fails**
  - Run: `uv run pytest tests/test_models.py -v`
  - Expected: FAIL with `ModuleNotFoundError: No module named 'aiotweetapi.models'`.

- [ ] **Step 3: Implement `src/aiotweetapi/models/*.py`**
  - Implement `TweetAPIModel` in `common.py` with `ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="allow")`.
  - Match fields in `tests/fixtures/openapi-v2.json` for every schema; mark fields optional/nullable where upstream may omit them.
  - Implement `SearchResponse` item validator discriminating `Tweet` (has `text`/`fullText`/`author` or `conversationId`) vs `User` (has `username`/`followerCount`/`followingCount`) with dict fallback.
  - Implement open models (`DmInboxResponse`, `DmTimelineResponse`, `DmUpdatesResponse`, `FlexibleDataResponse`) inheriting `TweetAPIModel`.
  - Re-export all public models in `models/__init__.py`.

- [ ] **Step 4: Run tests and static checks**
  - Run: `uv run pytest tests/test_models.py -v && uv run ruff check src/aiotweetapi/models tests/test_models.py && uv run mypy src`
  - Expected: PASS.

- [ ] **Step 5: Commit**
  ```bash
  git add src/aiotweetapi/models tests/test_models.py
  git commit -m "feat: add Pydantic v2 request and response models"
  ```

---

### Task 4: AsyncTweetAPI Client, Transport, Retries & BaseResource

**Files:**
- Create: `src/aiotweetapi/client.py`
- Create: `src/aiotweetapi/resources/_base.py`
- Test: `tests/test_client.py`

**Interfaces:**
- Consumes: `aiotweetapi.errors`, `aiotweetapi.models.common.RateLimitInfo`
- Produces:
  - `AsyncTweetAPI` with `__aenter__`, `__aexit__`, `aclose()`, `rate_limit_info: RateLimitInfo | None`, `_get()`, `_post()`, `_request()`
  - `EndpointSpec(NamedTuple)` (`method: str`, `path: str`, `required_params: tuple[str, ...] = ()`)
  - `BaseResource` with `_client: AsyncTweetAPI`, `ENDPOINT_SPECS: ClassVar[tuple[EndpointSpec, ...]] = ()`, `join_csv(value: str | Sequence[str]) -> str`, `dump_input(value: BaseModel | dict[str, Any] | None) -> dict[str, Any] | None`

- [ ] **Step 1: Write failing tests in `tests/test_client.py`**
  ```python
  async def test_client_lifecycle_and_safe_repr():
      # Empty api_key raises ValueError; repr masks api_key;
      # Injected http_client is NOT closed on `async with` exit; owned client IS closed.
      ...


  async def test_write_post_does_not_retry_on_network_or_500_but_retries_429_with_retry_after():
      # POST with read=False:
      # 1) NetworkError -> raises immediately (1 attempt)
      # 2) HTTP 500 -> raises immediately (1 attempt)
      # 3) HTTP 429 with Retry-After: "0" / "1" -> retries and succeeds
      # 4) HTTP 429 with code="QUOTA_EXHAUSTED" -> raises immediately (1 attempt)
      ...


  async def test_read_retry_backoff_rate_limit_info_and_media_timeout():
      # GET retries on 500/NetworkError up to max_retries;
      # Updates client.rate_limit_info from x-ratelimit-* headers;
      # upload=True passes media_timeout (>= 120s) to httpx2 request.
      ...
  ```

- [ ] **Step 2: Run test to verify it fails**
  - Run: `uv run pytest tests/test_client.py -v`
  - Expected: FAIL with `ModuleNotFoundError: No module named 'aiotweetapi.client'`.

- [ ] **Step 3: Implement `src/aiotweetapi/client.py` and `src/aiotweetapi/resources/_base.py`**
  - Implement `AsyncTweetAPI` (constructor validation, timeout/media_timeout resolution, `_owns_client`, `X-API-Key` header injection per request, `rate_limit_info` header parsing, `_is_retryable(error, read)` matching spec, `_calculate_retry_delay` capping `Retry-After` by `max_retry_delay` and using `asyncio.sleep`).
  - Implement `BaseResource`, `EndpointSpec`, `join_csv`, and `dump_input` (using `model_dump(by_alias=True, exclude_none=True)` for Pydantic models).

- [ ] **Step 4: Run tests and static checks**
  - Run: `uv run pytest tests/test_client.py -v && uv run ruff check src/aiotweetapi/client.py src/aiotweetapi/resources/_base.py tests/test_client.py && uv run mypy src`
  - Expected: PASS.

- [ ] **Step 5: Commit**
  ```bash
  git add src/aiotweetapi/client.py src/aiotweetapi/resources/_base.py tests/test_client.py
  git commit -m "feat: add AsyncTweetAPI client, retry logic, and BaseResource"
  ```

---

### Task 5: Async Cursor Pagination (`paginate_pages`, `paginate`)

**Files:**
- Create: `src/aiotweetapi/pagination.py`
- Test: `tests/test_pagination.py`

**Interfaces:**
- Produces:
  - `async def paginate_pages(fetcher: Callable[[str | None], Awaitable[PageT]], *, max_pages: int | None = None, max_empty_pages: int = 1) -> AsyncIterator[PageT]`
  - `async def paginate(fetcher: Callable[[str | None], Awaitable[Any]], *, max_pages: int | None = None, max_empty_pages: int = 1) -> AsyncIterator[Any]`

- [ ] **Step 1: Write failing tests in `tests/test_pagination.py`**
  ```python
  async def test_empty_page_retries_once_and_stops_on_second_empty():
      # Page 1: data=[], nextCursor="c1" -> retries with "c1"
      # Page 2: data=[], nextCursor="c2" -> stops (total 2 fetches)
      ...


  async def test_empty_page_recovers_and_resets_counter():
      # Page 1: data=[], nextCursor="c1" -> retries
      # Page 2: data=[item1], nextCursor="c2" -> resets consecutive_empty=0
      # Page 3: data=[], nextCursor="c3" -> retries again!
      # Page 4: data=[item2], nextCursor=None -> yields [item1, item2]
      ...


  async def test_max_empty_pages_zero_and_stuck_cursor_guard_and_all_envelopes():
      # 1) max_empty_pages=0 stops on first empty page
      # 2) next_cursor == current_cursor stops immediately
      # 3) Supports PageResponse (pagination.next_cursor), CommunitySearchResponse (next_cursor),
      #    and DmConversationResponse (cursor + has_more)
      ...
  ```

- [ ] **Step 2: Run test to verify it fails**
  - Run: `uv run pytest tests/test_pagination.py -v`
  - Expected: FAIL with `ModuleNotFoundError: No module named 'aiotweetapi.pagination'`.

- [ ] **Step 3: Implement `src/aiotweetapi/pagination.py`**
  - Implement cursor/items/has_more extractors for all 3 envelope shapes and the `consecutive_empty` + `max_empty_pages` + `next_cursor == cursor` loop.

- [ ] **Step 4: Run tests and static checks**
  - Run: `uv run pytest tests/test_pagination.py -v && uv run ruff check src/aiotweetapi/pagination.py tests/test_pagination.py && uv run mypy src`
  - Expected: PASS.

- [ ] **Step 5: Commit**
  ```bash
  git add src/aiotweetapi/pagination.py tests/test_pagination.py
  git commit -m "feat: add async pagination with empty-page retry and cursor guard"
  ```

---

### Task 6: Core Read Resources (`user`, `tweet`, `explore`, `trends`, `space`, `account`)

**Files:**
- Create: `src/aiotweetapi/resources/user.py`
- Create: `src/aiotweetapi/resources/tweet.py`
- Create: `src/aiotweetapi/resources/explore.py`
- Create: `src/aiotweetapi/resources/trends.py`
- Create: `src/aiotweetapi/resources/space.py`
- Create: `src/aiotweetapi/resources/account.py`
- Test: `tests/test_resources_read.py`

**Interfaces:**
- Consumes: `BaseResource`, `EndpointSpec`, `join_csv`, domain models
- Produces: `UserResource` (27), `TweetResource` (6, `translate` with `read=True`), `ExploreResource` (1), `TrendsResource` (2), `SpaceResource` (2), `AccountResource` (1) — 39 endpoints total.

- [ ] **Step 1: Write failing tests in `tests/test_resources_read.py`**
  - Verify request method, path, query/JSON params (including `str | Sequence[str]` CSV serialization for `get_by_usernames`, `get_by_user_ids`, `tweet.get_details_by_ids`), `read=True` on `tweet.translate`, and response model validation for representative methods across all 6 resources.

- [ ] **Step 2: Run test to verify it fails**
  - Run: `uv run pytest tests/test_resources_read.py -v`
  - Expected: FAIL with `ModuleNotFoundError`.

- [ ] **Step 3: Implement the 6 read resource modules**
  - Register `ENDPOINT_SPECS` on each resource class and implement all 39 `async def` keyword-only methods matching `docs/superpowers/specs/2026-12-09-aiotweetapi-design.md` Section 5.3 and `tests/fixtures/openapi-v2.json`.

- [ ] **Step 4: Run tests and static checks**
  - Run: `uv run pytest tests/test_resources_read.py -v && uv run ruff check src/aiotweetapi/resources tests/test_resources_read.py && uv run mypy src`
  - Expected: PASS.

- [ ] **Step 5: Commit**
  ```bash
  git add src/aiotweetapi/resources/user.py src/aiotweetapi/resources/tweet.py src/aiotweetapi/resources/explore.py src/aiotweetapi/resources/trends.py src/aiotweetapi/resources/space.py src/aiotweetapi/resources/account.py tests/test_resources_read.py
  git commit -m "feat: add read resources (user, tweet, explore, trends, space, account)"
  ```

---

### Task 7: Write & Account-Action Resources (`post`, `interaction`, `profile`, `auth`)

**Files:**
- Create: `src/aiotweetapi/resources/post.py`
- Create: `src/aiotweetapi/resources/interaction.py`
- Create: `src/aiotweetapi/resources/profile.py`
- Create: `src/aiotweetapi/resources/auth.py`
- Test: `tests/test_resources_write.py`

**Interfaces:**
- Consumes: `BaseResource`, `EndpointSpec`, `dump_input`, request/response models
- Produces: `PostResource` (12), `InteractionResource` (25, including `add_member_to_list` & `remove_member_from_list`), `ProfileResource` (6), `AuthResource` (1) — 44 methods covering 42 unique OpenAPI endpoints.

- [ ] **Step 1: Write failing tests in `tests/test_resources_write.py`**
  - Verify JSON body serialization (including `PollInput` / `ReplyOptionInput` / `TweetMediaInput` / `UploadMediaInput` / `ProfileMediaInput` as both model and dict), `upload=True` (`media_timeout`) on `post.upload_media`, `post.create_post_with_media`, `post.reply_post_with_media`, `profile.avatar`, `profile.banner`, `read=False` non-retry behavior on write POSTs, and `auth.login()` stateless return of `LoginResponse`.

- [ ] **Step 2: Run test to verify it fails**
  - Run: `uv run pytest tests/test_resources_write.py -v`
  - Expected: FAIL with `ModuleNotFoundError`.

- [ ] **Step 3: Implement `post.py`, `interaction.py`, `profile.py`, and `auth.py`**
  - Register `ENDPOINT_SPECS` on each resource class and implement all 44 methods matching Section 5.3 and `tests/fixtures/openapi-v2.json`.

- [ ] **Step 4: Run tests and static checks**
  - Run: `uv run pytest tests/test_resources_write.py -v && uv run ruff check src/aiotweetapi/resources tests/test_resources_write.py && uv run mypy src`
  - Expected: PASS.

- [ ] **Step 5: Commit**
  ```bash
  git add src/aiotweetapi/resources/post.py src/aiotweetapi/resources/interaction.py src/aiotweetapi/resources/profile.py src/aiotweetapi/resources/auth.py tests/test_resources_write.py
  git commit -m "feat: add write and account-action resources (post, interaction, profile, auth)"
  ```

---

### Task 8: Collection & Messaging Resources (`list_`, `community`, `dm`, `xchat`)

**Files:**
- Create: `src/aiotweetapi/resources/list_.py`
- Create: `src/aiotweetapi/resources/community.py`
- Create: `src/aiotweetapi/resources/dm.py`
- Create: `src/aiotweetapi/resources/xchat.py`
- Test: `tests/test_resources_collections_messaging.py`

**Interfaces:**
- Consumes: `BaseResource`, `EndpointSpec`, `join_csv`, `dump_input`, request/response models
- Produces: `ListResource` (9), `CommunityResource` (13), `UnencryptedDMResource` (8), `XChatResource` (5) — 35 endpoints total.

- [ ] **Step 1: Write failing tests in `tests/test_resources_collections_messaging.py`**
  - Verify `list` CRUD & pagination endpoints, `community` read/post/quote/reply/membership endpoints (`upload=True` on media variants), `dm.get_dm_permissions` CSV query serialization + `dm.send_dm` (`upload=True` only when `media is not None`), and `xchat` endpoints (`read=True` on `get_conversations`, `get_history`, `can_dm`; `user_ids` serialized as JSON array).

- [ ] **Step 2: Run test to verify it fails**
  - Run: `uv run pytest tests/test_resources_collections_messaging.py -v`
  - Expected: FAIL with `ModuleNotFoundError`.

- [ ] **Step 3: Implement `list_.py`, `community.py`, `dm.py`, and `xchat.py`**
  - Register `ENDPOINT_SPECS` on each resource class and implement all 35 methods matching Section 5.3 and `tests/fixtures/openapi-v2.json`.

- [ ] **Step 4: Run tests and static checks**
  - Run: `uv run pytest tests/test_resources_collections_messaging.py -v && uv run ruff check src/aiotweetapi/resources tests/test_resources_collections_messaging.py && uv run mypy src`
  - Expected: PASS.

- [ ] **Step 5: Commit**
  ```bash
  git add src/aiotweetapi/resources/list_.py src/aiotweetapi/resources/community.py src/aiotweetapi/resources/dm.py src/aiotweetapi/resources/xchat.py tests/test_resources_collections_messaging.py
  git commit -m "feat: add list, community, dm, and xchat resources"
  ```

---

### Task 9: Wiring, Public Exports, OpenAPI Contract Test, README & Full Quality Gate

**Files:**
- Create: `src/aiotweetapi/resources/__init__.py`
- Modify: `src/aiotweetapi/client.py` (attach all 14 resource namespaces)
- Modify: `src/aiotweetapi/__init__.py` (export `AsyncTweetAPI`, errors, `ErrorCode`, `paginate`, `paginate_pages`, and public models)
- Create: `tests/test_openapi_contract.py`
- Create: `README.md`

**Interfaces:**
- Produces: Complete `aiotweetapi` public API surface and automated 116-endpoint OpenAPI contract gate.

- [ ] **Step 1: Write failing OpenAPI contract test in `tests/test_openapi_contract.py`**
  ```python
  def test_all_116_openapi_endpoints_are_covered():
      spec = json.loads(Path("tests/fixtures/openapi-v2.json").read_text())
      expected = {
          (method.upper(), path)
          for path, item in spec["paths"].items()
          for method in item
          if method.lower() in {"get", "post", "put", "delete", "patch"}
      }
      assert len(expected) == 116
      client = AsyncTweetAPI(api_key="test-key")
      registered = {
          (ep.method.upper(), ep.path)
          for resource in client._resources()
          for ep in resource.ENDPOINT_SPECS
      }
      assert expected == registered
  ```

- [ ] **Step 2: Run test to verify it fails**
  - Run: `uv run pytest tests/test_openapi_contract.py -v`
  - Expected: FAIL (`_resources` / attached attributes missing).

- [ ] **Step 3: Wire resources into `AsyncTweetAPI`, export public API in `__init__.py`, and write `README.md`**
  - Attach all 14 resource attributes (`user`, `tweet`, `post`, `interaction`, `list`, `profile`, `community`, `space`, `explore`, `trends`, `auth`, `xchat`, `dm`, `account`) on `AsyncTweetAPI` and expose `_resources()`.
  - Export public symbols in `src/aiotweetapi/__init__.py` and `src/aiotweetapi/resources/__init__.py`.
  - Write concise `README.md` with installation, quickstart (`async with AsyncTweetAPI(...)`), pagination (`paginate` / `paginate_pages` including `max_empty_pages`), custom `httpx2.AsyncClient`, and error handling.

- [ ] **Step 4: Run full test & quality gate**
  - Run: `uv run pytest -v && uv run ruff check . && uv run ruff format --check . && uv run mypy src`
  - Expected: All tests pass (including 116/116 OpenAPI contract check), `ruff check`, `ruff format --check`, and `mypy src` pass with 0 errors.

- [ ] **Step 5: Commit**
  ```bash
  git add src/aiotweetapi/__init__.py src/aiotweetapi/client.py src/aiotweetapi/resources/__init__.py tests/test_openapi_contract.py README.md
  git commit -m "feat: wire all 14 resources, public exports, and OpenAPI contract test"
  ```

# aiotweetapi 异步 Python SDK 设计文档

> 状态：已确认（Approved with Pagination Amendment）
> 日期：2026-12-09
> 基准契约：TweetAPI v2 OpenAPI 3.0.3（`https://tweetapi.com/openapi-v2.json`，v2.0.0，116 个接口）

---

## 1. 意图与背景（Intent & Why）

为 TweetAPI v2（`https://api.tweetapi.com`，`/tw-v2/*`）构建原生的异步 Python SDK `aiotweetapi`。

TweetAPI 官方提供的 Python SDK（`tweetapi/python`）目前仅支持同步调用（基于 `requests`，返回原始 `dict` + `TypedDict` 类型提示）。在高并发采集、异步任务队列（`asyncio`）以及现代 FastAPI / Pydantic 服务中，阻塞式 HTTP 客户端与无运行时校验的字典返回体存在明显短板。

`aiotweetapi` 基于 `httpx2` 与 `Pydantic v2` 提供完整的 `async/await` 原生客户端、强类型响应/请求模型、自动游标分页、指数退避重试与分层异常体系，同时保留与官方 SDK 一致的 14 个资源命名空间，覆盖全部 116 个公开接口。

---

## 2. 目标、非目标与反目标（Goals / Non-Goals / Anti-Goals）

### Goals（目标）
- **原生异步客户端 `AsyncTweetAPI`**：基于 `httpx2.AsyncClient`，支持 `async with` 上下文管理、`await client.aclose()`，以及外部传入 `http_client: httpx2.AsyncClient` 复用连接池。
- **100% 接口覆盖**：按 14 个资源命名空间组织（共 118 个方法，含 `interaction` 上 2 个与官方同步 SDK 对齐的列表成员便捷别名），完整覆盖 `openapi-v2.json` 全部 116 个操作。
- **Pydantic v2 强类型模型**：统一 Python `snake_case` 属性访问，自动映射 API 的 `camelCase` JSON 字段，所有响应模型开启 `extra="allow"` 确保上游新增字段时不破坏反序列化。
- **异步游标分页**：提供 `paginate()` 与 `paginate_pages()` 异步迭代器，兼容标准 `pagination.nextCursor`、顶层 `nextCursor` 与 `cursor + hasMore` 三种分页信封。
- **生产级可靠性**：内置错误码枚举与分层异常体系、响应头限流状态追踪（`rate_limit_info`）、针对网络错误 / `429` / `5xx` 的指数退避重试（尊重 `Retry-After`）、不可重试业务错误码拦截、以及媒体上传专用长超时（`media_timeout`）。
- **契约与离线测试保障**：将官方 `openapi-v2.json` 快照保存在 `tests/fixtures/openapi-v2.json`，通过 `tests/test_openapi_contract.py` 自动校验 116 个 `(method, path)` 零遗漏；所有单元测试使用 `httpx2.MockTransport` 离线运行。
- **完整类型支持**：PEP 561（`py.typed`），通过 `ruff` 检查与 `mypy src` 静态类型检查。

### Non-Goals（非目标）
- 不提供同步封装客户端（如 `TweetAPI` 同步包装器）。
- 不做 `twscrape` 模型兼容层（已由用户明确放弃）。
- 不实现 WebSocket / SSE 流式协议（TweetAPI v2 为纯 JSON REST API）。
- 不提供 CLI 命令行工具。
- 不使用构建期 OpenAPI 代码生成器。

### Anti-Goals（反目标）
- **禁止在响应模型中使用 `extra="forbid"`**：防止上游接口增量返回新字段时导致生产环境解析崩溃。
- **禁止对不可重试错误进行盲目重试**：如额度耗尽、订阅失效、代理故障、不支持的登录步骤等。
- **禁止在 `__repr__`、日志或异常信息中泄露 `api_key` 或 `auth_token`**。
- **禁止引入冗余运行时依赖**：运行时依赖严格限制在 `httpx2` 和 `pydantic`。

---

## 3. 约束条件（Constraints）

- **Python 版本**：`>= 3.11`（由 `httpx2` 最低版本要求决定）。
- **运行时依赖**：仅限 `httpx2>=2.18.0` 与 `pydantic>=2.10.0`。
- **打包与目录规范**：`uv` + `hatchling`，采用 `src/aiotweetapi/` 布局，许可证为 MIT（沿用仓库现有 `LICENSE`）。
- **开发与测试工具链**：`pytest`、`pytest-asyncio`、`ruff`、`mypy`；HTTP 测试 mock 使用 `httpx2.MockTransport`（不使用绑定旧版 `httpx` 的 `respx`）。
- **上游 API 基准**：`https://tweetapi.com/openapi-v2.json`（OpenAPI 3.0.3，v2.0.0，116 个操作，认证方式为 `X-API-Key` 请求头，`application/json` 请求与响应）。实现阶段需将该文件下载并锁定为 `tests/fixtures/openapi-v2.json`。
- **PyPI 依赖来源**：`httpx2>=2.18.0`（`pydantic/httpx2`，标准 PyPI 包，公开异步 API `AsyncClient` / `Timeout` / `MockTransport` 与 `httpx` 兼容）与 `pydantic>=2.10.0`，无需额外私有源配置。

---

## 4. 技术方案对比（Approaches）

- **方案 1（已选定）：手写分层异步 SDK + OpenAPI 契约测试**
  - 按官方 `tweetapi/python` 的 14 个资源模块手写全部异步接口与 Pydantic v2 模型，同时通过 `tests/fixtures/openapi-v2.json` 和自动化契约测试保证全部 116 个接口的路由、HTTP 方法与必选参数 100% 覆盖。
  - **优势**：方法签名自然、支持 `str | Sequence[str]` 等便捷入参、能优雅处理 `openapi-v2.json` 中的空 schema（如 `DmInboxResponse`、`Conversation`、`FlexibleDataResponse`）及 `allOf`/`oneOf` 组合请求体，IDE 补全与文档体验最佳。
  - **代价**：未来上游新增接口时需手动补充对应方法与模型。

- **方案 2（已放弃）：基于 `openapi-v2.json` 自动代码生成 + 薄运行时壳**
  - **放弃原因**：`openapi-v2.json` 存在多处未展开的空 schema 与复杂 `allOf`/`oneOf` 请求体，自动生成的函数签名和模型名称繁琐别扭，维护和调用手感远不如手写清晰。

---

## 5. 详细设计（用户决策与设计决策）

### 5.1 用户已定决策
- 异步 HTTP 客户端：`httpx2`
- 数据校验与模型：`Pydantic v2`
- 模型体系：原生 TweetAPI 结构（不对齐 `twscrape`）
- 工程方案：方案 1（手写分层异步 SDK + OpenAPI 契约测试）

---

### 5.2 客户端核心设计 `AsyncTweetAPI`（设计决策）

```python
class AsyncTweetAPI:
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
    ) -> None: ...
```

- **参数校验**：`api_key` 为空时立即抛出 `ValueError("AsyncTweetAPI: api_key is required")`。
- **超时解析**：
  - 未传 `timeout` 时，默认 `connect=10.0s`、`read=30.0s`（若传入 `connect_timeout` / `read_timeout` 则分别覆盖）。
  - `media_timeout`：默认 `max(120.0, read_timeout)`（当 `read_timeout` 为 `None` 时保持 `None`）。用于媒体上传及带媒体发布接口。
- **无状态与认证边界**：`AsyncTweetAPI` 严格保持无状态（仅全局附带 `X-API-Key` 请求头）。`auth.login()` 仅返回 `LoginResponse`（包含 `data.cookies`、`data.user`、`data.timestamp`），客户端不缓存、不自动注入 `auth_token` 或 cookies；需要账号态的接口由调用方显式传入 `auth_token`。
- **连接生命周期**：
  - 支持 `async with AsyncTweetAPI(...) as client:` 与显式 `await client.aclose()`。
  - 仅当 `http_client is None`（即由 SDK 内部创建 `httpx2.AsyncClient`）时，`self._owns_client = True`，退出上下文或调用 `aclose()` 时关闭底层连接；若由外部注入 `http_client`，SDK 不关闭它。
  - 内部创建或使用外部传入的 `http_client` 时，每次请求自动附带 `X-API-Key` 请求头（不强行覆盖调用方 client 的其他全局配置）。
- **限流状态追踪**：`client.rate_limit_info: RateLimitInfo | None` 在每次收到响应后，从响应头 `x-ratelimit-limit`、`x-ratelimit-remaining`、`x-ratelimit-reset`、`retry-after` 解析并更新。
- **安全 `__repr__`**：隐藏 `api_key`（如 `AsyncTweetAPI(base_url='https://api.tweetapi.com', api_key='***')`）。

---

### 5.3 14 个资源命名空间与全量 116 个接口映射（设计决策）

`AsyncTweetAPI` 实例挂载以下 14 个资源属性（共 118 个方法，完整覆盖 OpenAPI 全部 116 个端点）：

1. **`user`**（27 个接口）
   - `get_by_username`, `get_by_usernames`, `get_by_user_id`, `get_by_user_ids`
   - `get_tweets`, `get_tweets_and_replies`, `get_posts`, `get_replies`, `get_reposts`, `get_photos`, `get_videos`, `get_highlights`, `get_articles`
   - `get_following`, `get_followers`, `get_verified_followers`, `get_subscriptions`
   - `get_following_v1`（`/tw-v2/user/following-list`）, `get_followers_v1`（`/tw-v2/user/followers-list`）
   - `get_following_ids`, `get_followers_ids`
   - `check_follow`（`/tw-v2/user/friendship`）, `about_account`
   - `get_affiliates`, `get_lists`, `get_list_memberships`, `get_similar_accounts`
2. **`tweet`**（6 个接口）
   - `get_details_and_conversation`（`/tw-v2/tweet/details`）, `get_details_by_ids`（`/tw-v2/tweet/details-by-ids`）, `get_retweets`, `get_quotes`, `get_hidden_replies`, `translate`
3. **`post`**（12 个方法：8 个 Post 标签接口 + 4 个与官方同步 SDK 对齐的贴文控制方法）
   - `create_post`, `create_post_quote`, `create_post_with_media`, `upload_media`, `get_media_status`, `reply_post`, `reply_post_with_media`, `delete_post`
   - `pin_post`, `unpin_post`, `hide_reply`, `unhide_reply`
4. **`interaction`**（25 个方法：对应 OpenAPI Interaction 标签其余 23 个接口 + `add_member_to_list` / `remove_member_from_list` 2 个便捷别名）
   - `get_bookmarks`, `get_likes`, `get_blocked_accounts`, `get_muted_accounts`, `get_follow_requests`, `accept_follow_request`, `deny_follow_request`
   - `favorite_post`（`/tw-v2/interaction/like-post`）, `unfavorite_post`（`/tw-v2/interaction/unlike-post`）
   - `retweet`, `delete_retweet`, `bookmark`, `delete_bookmark`, `vote_poll`
   - `follow`, `unfollow`, `remove_follower`, `block`, `unblock`, `mute`, `unmute`
   - `get_notifications`, `get_user_analytics`
   - 便捷别名：`add_member_to_list`（`/tw-v2/list/add-member`）, `remove_member_from_list`（`/tw-v2/list/remove-member`）
5. **`list`**（9 个接口）
   - `get_details`, `get_tweets`, `get_members`, `get_followers`, `search`, `create`, `delete`, `add_member`, `remove_member`
6. **`profile`**（6 个接口）
   - `update`, `update_username`, `avatar`, `banner`, `remove_banner`, `set_privacy`
7. **`community`**（13 个接口）
   - `get_details`, `get_tweets`, `get_media`, `get_members`, `search`
   - `create_post`, `create_post_with_media`, `reply_post`, `reply_post_with_media`, `create_quote`, `create_quote_with_media`, `join`, `leave`
8. **`space`**（2 个接口）
   - `get_by_id`, `get_stream_url`
9. **`explore`**（1 个接口）
   - `search`（`GET /tw-v2/search`）
10. **`trends`**（2 个接口）
    - `get`, `get_locations`
11. **`auth`**（1 个接口）
    - `login`（`POST /tw-v2/auth/login`）
12. **`xchat`**（5 个接口）
    - `setup`, `get_conversations`, `send`, `get_history`, `can_dm`
13. **`dm`**（8 个接口，Legacy Direct Messages）
    - `send_dm`, `get_dm_permissions`, `get_inbox_initial_state`, `get_inbox_trusted`, `get_inbox_untrusted`, `get_conversation`, `get_dm_user_updates`, `accept_conversation`
14. **`account`**（1 个接口）
    - `get_usage`（`GET /tw-v2/account/usage`）

---

### 5.4 参数与超时约定（设计决策）

- **全关键字参数（keyword-only）**：所有资源方法均采用 `async def method(self, *, ...)`，避免长参数列表的位置传参歧义，参数名统一为 `snake_case`。
- **批量 ID 参数兼容**：query 中的逗号分隔批量参数（`usernames`、`user_ids`、`ids`、`recipient_ids`）同时支持传入 `str` 或 `Sequence[str]`，SDK 自动序列化为逗号拼接字符串；JSON body 中的列表参数（如 `xchat.can_dm` 的 `user_ids`）直接发送 JSON 数组。
- **结构化请求输入**：`PollInput`、`ReplyOptionInput`、`TweetMediaInput`、`UploadMediaInput`、`ProfileMediaInput`、`DmMediaInput` 均允许调用方传入对应的 Pydantic 模型或等价的 `dict[str, Any]`，序列化时自动转为 API 所需的 `camelCase` 字段并忽略 `None` 值。
- **媒体长超时适用范围**：`post.upload_media`、`post.create_post_with_media`、`post.reply_post_with_media`、`community.create_post_with_media`、`community.reply_post_with_media`、`community.create_quote_with_media`、`profile.avatar`、`profile.banner`、以及携带 `media` 参数调用 `dm.send_dm` 时，自动使用 `media_timeout`。

---

### 5.5 Pydantic v2 模型体系（设计决策）

#### 基础配置
所有模型继承自公共基类 `TweetAPIModel(BaseModel)`：
```python
class TweetAPIModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        extra="allow",
    )
```
- Python 侧统一使用 `snake_case`（如 `user.follower_count`、`tweet.created_at`），也兼容按原 `camelCase` 别名构造或读取。
- `extra="allow"` 保证上游新增未建档字段时可自动透传到 `model_extra`，绝不抛出 `ValidationError`。

#### 响应信封与特化模型
保留与 API 一致的响应包装层，让调用方既能拿到强类型 `data`，也能直接访问 `pagination` / `next_cursor` 等元信息：
- **通用泛型信封**：`DataResponse[T]`（`data: T`）、`PageResponse[T]`（`data: list[T]`, `pagination: Pagination`）。
- **特化响应信封**：
  - `TweetDetailsResponse`：`data.tweet: Tweet | None`、`data.ancestors: list[Tweet]`、`data.replies: list[Tweet]`，并支持可选 `pagination: Pagination | None`。
  - `TweetLookupResponse`：`data.tweets: list[Tweet | None]`（保留未找到推文的 `None` 占位）。
  - `SearchResponse`：`data: list[Tweet | User]` + `pagination: Pagination`；通过字段特征（如 `Tweet` 的 `fullText`/`text`、`User` 的 `username`/`followerCount`）无歧义区分，遇到未识别结构时降级保留 `dict[str, Any]` 而不抛错。
  - `CommunitySearchResponse`：`data: list[CommunitySearchResult]` + 顶层 `next_cursor: str | None`。
  - `DmConversationResponse`（`messages`, `users`, `conversation_info`, `cursor`, `has_more`）、`DmSendResponse`、`DmPermissionsResponse`；以及针对 OpenAPI 中未展开/空 schema 的开放兼容模型（继承 `TweetAPIModel` 并通过 `extra="allow"` 透传字段）：`DmInboxResponse`、`DmTimelineResponse`、`DmUpdatesResponse`、`FlexibleDataResponse`。
  - `XChatSetupResponse`、`XChatConversationsResponse`、`XChatSendResponse`、`XChatHistoryResponse`、`XChatCanDmResponse`。
  - `LoginResponse`（`status`, `data.cookies`, `data.user`, `data.timestamp`）。
  - `ActionResponse`、`AccountUsageResponse`、`RelationshipResponse`、`AboutAccountResponse`、`UploadMediaResponse`、`MediaStatusResponse`、`UsernameResponse`、`PrivacyResponse`、`RawTranslationResponse`、`SpaceStreamResponse`、`FlexibleDataResponse`、`NotificationPageResponse`。
- **核心领域模型**：`User`、`Tweet`、`Media`、`Place`、`Card`、`CardBindingValue`、`TweetEntities`、`TweetPoll`、`NoteTweet`、`EditControl`、`Article`、`Community`、`CommunityMember`、`CommunitySearchResult`、`TwitterList`、`Space`、`Trend`、`TrendLocation`、`Pagination`、`RateLimitInfo`。

---

### 5.6 异步分页辅助（设计决策 + 用户翻页规则）

在 `aiotweetapi.pagination` 提供两个核心异步生成器：

- `async def paginate_pages(fetcher: Callable[[str | None], Awaitable[PageT]], *, max_pages: int | None = None, max_empty_pages: int = 1) -> AsyncIterator[PageT]`
- `async def paginate(fetcher: Callable[[str | None], Awaitable[PageT]], *, max_pages: int | None = None, max_empty_pages: int = 1) -> AsyncIterator[ItemT]`

**调用约定**：`paginate_pages` 与 `paginate` 统一以位置参数调用 `await fetcher(cursor)`（首轮传入 `None`）。因资源方法均为关键字参数，调用方通过 `lambda c: client.user.get_followers(user_id="...", cursor=c)` 传递（与官方 SDK 一致且保持 `mypy` 类型推导清晰）。

**游标与条目自动提取规则**：
1. 优先读取 `page.pagination.next_cursor`（标准 `PageResponse`）。
2. 若无 `pagination`，读取 `page.next_cursor`（如 `CommunitySearchResponse`、`XChatHistoryResponse`；若模型含 `has_more` 字段且为 `False`，则立即终止）。
3. 否则读取 `page.cursor`（如 `DmConversationResponse`、`XChatConversationsResponse`；同样尊重 `has_more`）。
4. `paginate()` 自动从 `page.data`（若不存在则按 `page.messages` / `page.conversations`）逐条 `yield` 元素。

**空数据页与游标保护规则（用户明确要求）**：
1. 当接口返回的数据列表为空（如 `data == []`、`messages == []`、`conversations == []`）但仍返回非空新游标时，累加连续空页计数 `consecutive_empty`。
2. 默认 `max_empty_pages = 1`：当 `consecutive_empty <= max_empty_pages`（首次遇到空页且拿到新游标）时，使用新游标再请求一次；若下一次请求仍然为空（`consecutive_empty > max_empty_pages`），立即结束退出，不再继续翻页。
3. 若重试后拿到非空数据，立即将 `consecutive_empty` 重置为 `0`，恢复正常翻页。
4. 当 `max_empty_pages = 0` 时，遇到首个空页即立刻停止。
5. 游标防死循环保护：无论当页是否为空，若返回的 `next_cursor` 为空或与当前请求游标相同（`next_cursor == cursor`），立即结束退出。
6. `paginate_pages()` 产出每次实际拉取的响应页并在满足终止条件时停止；`paginate()` 仅产出非空条目并在同一终止条件处退出。

---

### 5.7 异常体系与重试策略（设计决策）

#### 错误码枚举 `ErrorCode(StrEnum)`
覆盖官方全部已知错误码：
- 限流与配额：`RATE_LIMITED`、`QUOTA_EXHAUSTED`、`SUBSCRIPTION_INACTIVE`、`API_KEY_RATE_LIMITED`、`API_KEY_QUOTA_EXHAUSTED`
- 账号状态：`ACCOUNT_SUSPENDED`、`ACCOUNT_LOCKED`
- 代理问题：`PROXY_ERROR`、`PROXY_TIMEOUT`
- 登录流程：`INVALID_CREDENTIALS`、`TWO_FACTOR_REQUIRED`、`INVALID_TWO_FACTOR_CODE`、`EMAIL_VERIFICATION_REQUIRED`、`LOGIN_STEP_UNSUPPORTED`、`LOGIN_RUNTIME_UNAVAILABLE`
- 网络与兜底：`CONNECTION_ERROR`、`UNKNOWN_ERROR`

#### 错误响应格式与提取规则
- `/tw-v2` 路由均通过非 2xx HTTP 状态码（`400`、`401`、`403`、`404`、`429`、`5xx`）返回错误，不会用 `200 OK` 包装失败；响应体为扁平结构 `{"statusCode": int, "message": str, "code"?: str}`。
- 解析逻辑同时兼容扁平 `/tw-v2` 信封与嵌套 `{"error": {"code", "message", "details"}}` 结构；若响应头包含正整数 `Retry-After`，一并写入 `details["retryAfter"]`。

#### 分层异常
- `TweetAPIError(Exception)`（含 `message: str`, `code: str`, `status_code: int`, `details: dict[str, Any] | None`）
  - `AuthenticationError`（HTTP `401`）
  - `ForbiddenError`（HTTP `403`）
  - `NotFoundError`（HTTP `404`）
  - `ValidationError`（HTTP `400` / `422`）
  - `RateLimitError`（HTTP `429`，额外提供 `retry_after: int`，未返回响应头时默认 `60`）
  - `ServerError`（HTTP `5xx`）
  - `NetworkError`（传输层超时、DNS/连接失败等，`status_code=0`，`code=ErrorCode.CONNECTION_ERROR`，保留 `__cause__`）

#### 重试与退避策略（与官方 SDK 对齐）
- **区分只读与写操作**：
  - 所有 `GET` 请求以及语义只读的 `POST` 接口（`tweet.translate`、`xchat.get_conversations`、`xchat.get_history`、`xchat.can_dm`）标记为只读（`read=True`），在 `NetworkError`、HTTP `429`、HTTP `5xx` 时允许重试。
  - 写操作（`read=False`，如发推、点赞、关注、发送私信等）**仅在收到 HTTP `429` 或 `503` 且响应包含 `Retry-After` 时才重试**（此时请求尚未触达 X 平台，可安全重放；对网络超时或普通 `5xx` 不重试，避免重复发帖/重复发送私信）。
- **不可重试白名单（任何情况均立即抛出，不重试）**：
  - `QUOTA_EXHAUSTED`、`SUBSCRIPTION_INACTIVE`、`API_KEY_QUOTA_EXHAUSTED`
  - `PROXY_ERROR`、`PROXY_TIMEOUT`
  - `LOGIN_STEP_UNSUPPORTED`
- **等待时间计算**（使用 `await asyncio.sleep(...)`）：
  - 若响应包含合法正整数 `Retry-After`（或 `details["retryAfter"]`），等待 `min(float(retry_after), max_retry_delay)`；
  - 否则按指数退避加抖动计算：`capped = min(initial_retry_delay * (backoff_multiplier ** attempt), max_retry_delay)`，等待 `capped * (1.0 + random.uniform(0.0, 0.25))`。
- 最多重试 `max_retries` 次（设为 `0` 时关闭重试）。

---

### 5.8 目录结构与测试规划（设计决策）

```text
aiotweetapi/
├── LICENSE
├── README.md
├── pyproject.toml
├── docs/
│   └── superpowers/specs/
│       └── 2026-12-09-aiotweetapi-design.md
├── src/
│   └── aiotweetapi/
│       ├── __init__.py
│       ├── client.py
│       ├── errors.py
│       ├── pagination.py
│       ├── py.typed
│       ├── models/
│       │   ├── __init__.py
│       │   ├── common.py
│       │   ├── requests.py
│       │   ├── user.py
│       │   ├── tweet.py
│       │   ├── community.py
│       │   ├── list_.py
│       │   ├── space.py
│       │   ├── trends.py
│       │   ├── dm.py
│       │   ├── xchat.py
│       │   ├── account.py
│       │   └── auth.py
│       └── resources/
│           ├── __init__.py
│           ├── _base.py
│           ├── user.py
│           ├── tweet.py
│           ├── post.py
│           ├── interaction.py
│           ├── list_.py
│           ├── profile.py
│           ├── community.py
│           ├── space.py
│           ├── explore.py
│           ├── trends.py
│           ├── auth.py
│           ├── xchat.py
│           ├── dm.py
│           └── account.py
└── tests/
    ├── conftest.py
    ├── fixtures/
    │   └── openapi-v2.json
    ├── test_openapi_contract.py
    ├── test_client.py
    ├── test_errors.py
    ├── test_pagination.py
    ├── test_models.py
    └── test_resources_*.py
```

#### 验证方式
- **OpenAPI 契约测试（`tests/test_openapi_contract.py`）**：读取 `tests/fixtures/openapi-v2.json`，核对 SDK 内部路由注册表或所有资源方法，确保全部 116 个 `(HTTP method, path)` 端点及必选参数均有覆盖。
- **离线单元测试**：基于 `httpx2.MockTransport` 测试全部 14 个资源模块、请求序列化、响应模型解析、限流头解析、异常映射、重试退避与不可重试错误拦截、媒体长超时、客户端生命周期与异步分页。
- **静态检查与构建**：
  - `uv run pytest`
  - `uv run ruff check .`
  - `uv run ruff format --check .`
  - `uv run mypy src`

---

## 6. 留给实现阶段决定的细节（Left to the Builder）

- `client.py` 与 `resources/_base.py` 内部请求分发、序列化与参数清洗辅助函数的具体拆分方式。
- `tests/` 下各资源单测文件的拆分粒度及 Mock 构造辅助函数。
- `pyproject.toml` 中 `ruff` 规则集与 `mypy` 严格度具体配置（需保证 `mypy src` 零报错通过）。

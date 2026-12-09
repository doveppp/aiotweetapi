"""Tweet, media, poll, card, article, and search models."""

from __future__ import annotations

from typing import Any

from pydantic import Field, ValidationError, field_validator

from .common import DataResponse, PageResponse, Pagination, TweetAPIModel
from .user import User


class Media(TweetAPIModel):
    """Media attachment on a tweet."""

    id: str | None = None
    key: str | None = None
    type: str | None = None
    url: str | None = None
    display_url: str | None = None
    expanded_url: str | None = None
    thumbnail_url: str | None = None
    width: int | None = None
    height: int | None = None
    aspect_ratio: list[int | float] | None = None
    sizes: dict[str, Any] | None = None
    duration: float | None = None
    bitrate: int | None = None
    video_info: dict[str, Any] | None = None
    alt_text: str | None = None
    tagged_users: list[dict[str, Any]] | None = None
    monetizable: bool | None = None
    title: str | None = None
    description: str | None = None
    sensitive_media: bool | None = None
    features: dict[str, Any] | None = None
    media_availability: dict[str, Any] | None = None
    allow_download: bool | None = None
    media_stats: dict[str, Any] | None = None
    processing_info: dict[str, Any] | None = None
    source_status_id: str | None = None
    source_user_id: str | None = None
    stickers: list[dict[str, Any]] | None = None


class Place(TweetAPIModel):
    """Geo place attached to a tweet."""

    id: str | None = None
    name: str | None = None
    full_name: str | None = None
    country: str | None = None
    country_code: str | None = None
    place_type: str | None = None
    url: str | None = None
    bounding_box: dict[str, Any] | None = None
    centroid: dict[str, Any] | list[float] | None = None
    polylines: list[Any] | None = None
    contained_within: list[Any] | None = None
    attributes: dict[str, Any] | None = None


class CardBindingValue(TweetAPIModel):
    """Raw card binding entry."""

    type: str | None = None
    string_value: str | None = None
    boolean_value: bool | None = None
    image_value: dict[str, Any] | None = None
    image_color_value: dict[str, Any] | None = None
    user_value: dict[str, Any] | None = None
    scribe_key: str | None = None


class Card(TweetAPIModel):
    """Link/player/poll card attached to a tweet."""

    name: str | None = None
    url: str | None = None
    card_type: str | None = None
    type: str | None = None
    binding_values: dict[str, Any] | None = None
    raw_binding_values: dict[str, Any] | list[Any] | None = None
    card_platform: dict[str, Any] | None = None
    vanity_url: str | None = None
    user_refs_results: list[Any] | None = None
    image_url: str | None = None
    video_url: str | None = None
    player_url: str | None = None


class TweetEntities(TweetAPIModel):
    """Structured entities inside tweet text."""

    urls: list[dict[str, Any]] = Field(default_factory=list)
    user_mentions: list[dict[str, Any]] = Field(default_factory=list)
    hashtags: list[dict[str, Any]] = Field(default_factory=list)
    symbols: list[dict[str, Any]] = Field(default_factory=list)
    media: list[dict[str, Any]] = Field(default_factory=list)


class TweetPoll(TweetAPIModel):
    """Poll attached to a tweet."""

    id: str | None = None
    options: list[dict[str, Any]] | None = None
    end_datetime: str | None = None
    duration_minutes: int | None = None
    voting_status: str | None = None
    total_votes: int | None = None
    raw_binding_values: dict[str, Any] | list[Any] | None = None


class NoteTweet(TweetAPIModel):
    """Long-form note tweet payload."""

    id: str | None = None
    text: str = ""
    entities: dict[str, Any] = Field(default_factory=dict)
    richtext_tags: list[dict[str, Any]] = Field(default_factory=list)
    inline_media: list[dict[str, Any]] = Field(default_factory=list)
    is_expandable: bool = False


class EditControl(TweetAPIModel):
    """Tweet edit history metadata."""

    edit_tweet_ids: list[str] | None = None
    editable_until: str | None = None
    is_edit_eligible: bool | None = None
    edits_remaining: int | None = None
    initial_tweet_id: str | None = None


class Article(TweetAPIModel):
    """X Article attached to a tweet."""

    id: str
    title: str
    text: str
    preview_text: str
    cover_image_url: str | None = None


class Tweet(TweetAPIModel):
    """Twitter/X post or reply."""

    id: str
    url: str | None = None
    conversation_id: str | None = None
    text: str = ""
    full_text: str | None = None
    display_text_range: list[int] | None = None
    author: User | None = None
    source: str | None = None
    type: str | None = None
    reply_to: dict[str, Any] | None = None
    quoted_tweet: Tweet | None = None
    quoted_tweet_url: str | None = None
    reaction_context: dict[str, Any] | None = None
    retweeted_tweet: Tweet | None = None
    retweeted_by: dict[str, Any] | None = None
    is_retweet: bool | None = None
    is_quote: bool | None = None
    is_reply: bool | None = None
    is_note_tweet: bool | None = None
    display_type: str | None = None
    like_count: int | None = None
    retweet_count: int | None = None
    reply_count: int | None = None
    quote_count: int | None = None
    bookmark_count: int | None = None
    view_count: int | None = None
    views_state: str | None = None
    previous_counts: dict[str, Any] | None = None
    media: list[Media] | None = None
    has_video: bool | None = None
    poll: TweetPoll | None = None
    card: Card | None = None
    article: Article | None = None
    hashtags: list[str] | None = None
    mentions: list[str | dict[str, Any]] | None = None
    urls: list[str] | None = None
    symbols: list[str] | None = None
    entities: TweetEntities | None = None
    note_tweet: NoteTweet | None = None
    possibly_sensitive: bool | None = None
    possibly_sensitive_editable: bool | None = None
    limited_actions: str | None = None
    is_limited_reply: bool | None = None
    disallowed_reply_controls: list[str] | None = None
    quick_promote_eligibility: str | None = None
    has_ai_generated_media: bool | None = Field(default=None, alias="hasAIGeneratedMedia")
    is_paid_promotion: bool | None = None
    is_edited: bool | None = None
    edit_control: EditControl | None = None
    is_translatable: bool | None = None
    lang: str | None = None
    translated_text: str | None = None
    has_birdwatch_notes: bool | None = None
    birdwatch_pivot: dict[str, Any] | None = None
    conversation_control: dict[str, Any] | None = None
    is_promoted: bool | None = None
    promoted_metadata: dict[str, Any] | None = None
    community_id: str | None = None
    community_results: dict[str, Any] | None = None
    created_at: str | None = None
    is_pinned: bool | None = None
    place: Place | None = None


class TweetDetailsData(TweetAPIModel):
    """Payload for tweet details and conversation replies."""

    tweet: Tweet | None = None
    ancestors: list[Tweet] = Field(default_factory=list)
    replies: list[Tweet] = Field(default_factory=list)
    next_cursor: str | None = None


class TweetDetailsResponse(DataResponse[TweetDetailsData]):
    """Response for ``tweet.get_details_and_conversation``."""

    pagination: Pagination | None = None


class TweetLookupData(TweetAPIModel):
    """Payload for batch tweet lookup."""

    tweets: list[Tweet | None] = Field(default_factory=list)


class TweetLookupResponse(DataResponse[TweetLookupData]):
    """Response for ``tweet.get_details_by_ids``."""


class TweetPageResponse(PageResponse[Tweet]):
    """Paginated tweets response."""


def _coerce_search_item(item: Any) -> Tweet | User | dict[str, Any]:
    if isinstance(item, (Tweet, User)):
        return item
    if not isinstance(item, dict):
        return {"value": item}
    if "id" in item and any(
        k in item for k in ("text", "fullText", "full_text", "author", "conversationId")
    ):
        try:
            return Tweet.model_validate(item)
        except ValidationError:
            return item
    if "id" in item and any(
        k in item
        for k in (
            "username",
            "followerCount",
            "follower_count",
            "followingCount",
            "following_count",
        )
    ):
        try:
            return User.model_validate(item)
        except ValidationError:
            return item
    return item


class SearchResponse(TweetAPIModel):
    """Paginated search response containing tweets, users, or fallback dicts."""

    data: list[Tweet | User | dict[str, Any]] = Field(default_factory=list)
    pagination: Pagination = Field(default_factory=Pagination)

    @field_validator("data", mode="before")
    @classmethod
    def _parse_search_items(cls, value: Any) -> list[Tweet | User | dict[str, Any]]:
        if not isinstance(value, list):
            return []
        return [_coerce_search_item(item) for item in value]


class RawTranslationResponse(TweetAPIModel):
    """Response for ``tweet.translate``."""

    data: str | dict[str, Any]


class UploadMediaData(TweetAPIModel):
    """Uploaded media reference."""

    media_id: str
    media_key: str | None = None
    type: str | None = None
    size: int | None = None
    state: str | None = None
    progress_percent: int | None = None
    check_after_secs: int | None = None
    expires_after_secs: int | None = None


class UploadMediaResponse(DataResponse[UploadMediaData]):
    """Response for ``post.upload_media``."""


class MediaStatusData(TweetAPIModel):
    """Processing status of an uploaded media asset."""

    media_id: str
    state: str
    progress_percent: int | None = None
    check_after_secs: int | None = None
    error: Any = None
    expires_after_secs: int | None = None


class MediaStatusResponse(DataResponse[MediaStatusData]):
    """Response for ``post.get_media_status``."""

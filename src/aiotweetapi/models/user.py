"""User and profile models."""

from __future__ import annotations

from typing import Any

from .common import DataResponse, PageResponse, TweetAPIModel


class BioUrl(TweetAPIModel):
    """Expanded URL entity inside a user's bio."""

    url: str
    expanded_url: str
    display_url: str


class User(TweetAPIModel):
    """Twitter/X user profile."""

    id: str
    username: str
    name: str | None = None
    bio: str | None = None
    location: str | None = None
    website: str | None = None
    pinned_tweet_ids: list[str] | None = None
    profile_url: str | None = None
    bio_urls: list[BioUrl] | None = None
    bio_language: str | None = None
    avatar: str | None = None
    banner: str | None = None
    profile_image_shape: str | None = None
    verified: bool | None = None
    is_blue_verified: bool | None = None
    verified_type: str | None = None
    verification_type: str | None = None
    verified_since: str | None = None
    is_identity_verified: bool | None = None
    is_protected: bool | None = None
    possibly_sensitive: bool | None = None
    profile_interstitial_type: str | None = None
    withheld_in_countries: list[str] | None = None
    withheld_scope: str | None = None
    withheld_description: str | None = None
    is_unavailable: bool | None = None
    unavailable_reason: str | None = None
    parody_label: str | None = None
    is_automated: bool | None = None
    automated_by: str | None = None
    affiliation: dict[str, Any] | None = None
    professional: dict[str, Any] | None = None
    business_account: dict[str, Any] | None = None
    creator_subscriptions_count: int | None = None
    has_hidden_subscriptions: bool | None = None
    highlights_info: dict[str, Any] | None = None
    has_graduated_access: bool | None = None
    is_profile_translatable: bool | None = None
    has_custom_timelines: bool | None = None
    is_translator: bool | None = None
    can_dm: bool | None = None
    can_media_tag: bool | None = None
    want_retweets: bool | None = None
    translator_type: str | None = None
    super_follow_eligible: bool | None = None
    premium_gifting_eligible: bool | None = None
    can_pay: bool | None = None
    tip_jar: dict[str, Any] | None = None
    extended_profile: dict[str, Any] | None = None
    affiliates_highlighted_label: dict[str, Any] | None = None
    default_profile: bool | None = None
    default_profile_image: bool | None = None
    follower_count: int | None = None
    following_count: int | None = None
    tweet_count: int | None = None
    listed_count: int | None = None
    fast_followers_count: int | None = None
    normal_followers_count: int | None = None
    seed_post_count: int | None = None
    media_count: int | None = None
    favorites_count: int | None = None
    created_at: str | None = None


class UserResponse(DataResponse[User]):
    """Single user response."""


class UserArrayResponse(DataResponse[list[User]]):
    """Batch user lookup response."""


class UserPageResponse(PageResponse[User]):
    """Paginated users response."""


class RelationshipData(TweetAPIModel):
    """Friendship status between two users."""

    source_id: str | None = None
    target_id: str | None = None
    following: bool | None = None
    followed_by: bool | None = None
    can_dm: bool | None = None


class RelationshipResponse(DataResponse[RelationshipData | None]):
    """Friendship lookup response."""


class AboutAccountData(TweetAPIModel):
    """Account transparency / about-account metadata."""

    id: str | None = None
    username: str | None = None
    name: str | None = None
    created_at: str | None = None
    verified: bool | None = None
    is_blue_verified: bool | None = None
    is_protected: bool | None = None


class AboutAccountResponse(DataResponse[AboutAccountData]):
    """About-account lookup response."""


class UsernameData(TweetAPIModel):
    """Updated username payload."""

    username: str


class UsernameResponse(DataResponse[UsernameData]):
    """Response for ``profile.update_username``."""


class PrivacyData(TweetAPIModel):
    """Updated privacy setting payload."""

    is_private: bool


class PrivacyResponse(DataResponse[PrivacyData]):
    """Response for ``profile.set_privacy``."""

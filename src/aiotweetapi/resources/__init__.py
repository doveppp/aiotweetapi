"""TweetAPI v2 resource namespaces."""

from ._base import BaseResource, EndpointSpec
from .account import AccountResource
from .auth import AuthResource
from .community import CommunityResource
from .dm import UnencryptedDMResource
from .explore import ExploreResource
from .interaction import InteractionResource
from .list_ import ListResource
from .post import PostResource
from .profile import ProfileResource
from .space import SpaceResource
from .trends import TrendsResource
from .tweet import TweetResource
from .user import UserResource
from .xchat import XChatResource

__all__ = [
    "AccountResource",
    "AuthResource",
    "BaseResource",
    "CommunityResource",
    "EndpointSpec",
    "ExploreResource",
    "InteractionResource",
    "ListResource",
    "PostResource",
    "ProfileResource",
    "SpaceResource",
    "TrendsResource",
    "TweetResource",
    "UnencryptedDMResource",
    "UserResource",
    "XChatResource",
]

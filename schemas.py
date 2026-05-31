from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CommentLikes(BaseModel):
    comment_id: int
    user_id: int
    created_at_dt: Optional[Any]=None


class ReadCommentLikes(BaseModel):
    comment_id: int
    user_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CommentMentions(BaseModel):
    comment_id: int
    mentioned_user_id: int
    created_at_dt: Optional[Any]=None


class ReadCommentMentions(BaseModel):
    comment_id: int
    mentioned_user_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Comments(BaseModel):
    post_id: int
    user_id: int
    body: str
    parent_comment_id: Optional[Union[int, float]]=None
    like_count: int
    is_pinned: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadComments(BaseModel):
    post_id: int
    user_id: int
    body: str
    parent_comment_id: Optional[Union[int, float]]=None
    like_count: int
    is_pinned: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Follows(BaseModel):
    created_at_dt: Optional[Any]=None


class ReadFollows(BaseModel):
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Hashtags(BaseModel):
    tag: str
    post_count: int
    created_at_dt: Optional[Any]=None


class ReadHashtags(BaseModel):
    tag: str
    post_count: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Interests(BaseModel):
    name: str
    icon_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadInterests(BaseModel):
    name: str
    icon_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationPreferences(BaseModel):
    user_id: int
    notification_type: str
    push_enabled: int
    in_app_enabled: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNotificationPreferences(BaseModel):
    user_id: int
    notification_type: str
    push_enabled: int
    in_app_enabled: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    recipient_id: int
    actor_id: Optional[Union[int, float]]=None
    notification_type: str
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    recipient_id: int
    actor_id: Optional[Union[int, float]]=None
    notification_type: str
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PollOptions(BaseModel):
    post_id: int
    option_text: str
    vote_count: int
    position: int
    created_at_dt: Optional[Any]=None


class ReadPollOptions(BaseModel):
    post_id: int
    option_text: str
    vote_count: int
    position: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PollVotes(BaseModel):
    poll_option_id: int
    user_id: int
    created_at_dt: Optional[Any]=None


class ReadPollVotes(BaseModel):
    poll_option_id: int
    user_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PostHashtags(BaseModel):
    post_id: int
    hashtag_id: int
    created_at_dt: Optional[Any]=None


class ReadPostHashtags(BaseModel):
    post_id: int
    hashtag_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PostMedia(BaseModel):
    post_id: int
    media_url: str
    media_type: str
    position: int
    created_at_dt: Optional[Any]=None


class ReadPostMedia(BaseModel):
    post_id: int
    media_url: str
    media_type: str
    position: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PostMentions(BaseModel):
    post_id: int
    mentioned_user_id: int
    created_at_dt: Optional[Any]=None


class ReadPostMentions(BaseModel):
    post_id: int
    mentioned_user_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Posts(BaseModel):
    user_id: int
    caption: Optional[str]=None
    media_url: Optional[str]=None
    content_type: str
    reaction_count: int
    comment_count: int
    share_count: int
    is_archived: int
    scheduled_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPosts(BaseModel):
    user_id: int
    caption: Optional[str]=None
    media_url: Optional[str]=None
    content_type: str
    reaction_count: int
    comment_count: int
    share_count: int
    is_archived: int
    scheduled_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PrivacySettings(BaseModel):
    user_id: int
    is_private_account: int
    show_activity_status: int
    allow_story_replies: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPrivacySettings(BaseModel):
    user_id: int
    is_private_account: int
    show_activity_status: int
    allow_story_replies: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    website_url: Optional[str]=None
    follower_count: int
    following_count: int
    post_count: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    website_url: Optional[str]=None
    follower_count: int
    following_count: int
    post_count: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reactions(BaseModel):
    post_id: int
    user_id: int
    reaction_type: str
    created_at_dt: Optional[Any]=None


class ReadReactions(BaseModel):
    post_id: int
    user_id: int
    reaction_type: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SavedPosts(BaseModel):
    user_id: int
    post_id: int
    created_at_dt: Optional[Any]=None


class ReadSavedPosts(BaseModel):
    user_id: int
    post_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Stories(BaseModel):
    user_id: int
    media_url: str
    media_type: str
    overlay_data: Optional[str]=None
    view_count: int
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None


class ReadStories(BaseModel):
    user_id: int
    media_url: str
    media_type: str
    overlay_data: Optional[str]=None
    view_count: int
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StoryHighlightItems(BaseModel):
    highlight_id: int
    story_id: int
    position: int
    created_at_dt: Optional[Any]=None


class ReadStoryHighlightItems(BaseModel):
    highlight_id: int
    story_id: int
    position: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StoryHighlights(BaseModel):
    user_id: int
    title: str
    cover_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadStoryHighlights(BaseModel):
    user_id: int
    title: str
    cover_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StoryReactions(BaseModel):
    story_id: int
    user_id: int
    reaction_type: str
    created_at_dt: Optional[Any]=None


class ReadStoryReactions(BaseModel):
    story_id: int
    user_id: int
    reaction_type: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StoryViews(BaseModel):
    story_id: int
    viewer_id: int
    viewed_at_dt: Optional[Any]=None


class ReadStoryViews(BaseModel):
    story_id: int
    viewer_id: int
    viewed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserInterests(BaseModel):
    user_id: int
    interest_id: int
    created_at_dt: Optional[Any]=None


class ReadUserInterests(BaseModel):
    user_id: int
    interest_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPostHashtags(BaseModel):
    post_id: Union[int, float] = Field(...)
    hashtag_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostHashtagsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    hashtag_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPosts(BaseModel):
    user_id: Union[int, float] = Field(...)
    caption: Optional[str]=None
    media_url: Optional[str]=None
    content_type: str = Field(..., max_length=20)
    reaction_count: Union[int, float] = Field(...)
    comment_count: Union[int, float] = Field(...)
    share_count: Union[int, float] = Field(...)
    is_archived: Union[int, float] = Field(...)
    scheduled_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    caption: Optional[str]=None
    media_url: Optional[str]=None
    content_type: str = Field(..., max_length=20)
    reaction_count: Union[int, float] = Field(...)
    comment_count: Union[int, float] = Field(...)
    share_count: Union[int, float] = Field(...)
    is_archived: Union[int, float] = Field(...)
    scheduled_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrivacySettings(BaseModel):
    user_id: Union[int, float] = Field(...)
    is_private_account: Union[int, float] = Field(...)
    show_activity_status: Union[int, float] = Field(...)
    allow_story_replies: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrivacySettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    is_private_account: Union[int, float] = Field(...)
    show_activity_status: Union[int, float] = Field(...)
    allow_story_replies: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSavedPosts(BaseModel):
    user_id: Union[int, float] = Field(...)
    post_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSavedPostsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    post_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInterests(BaseModel):
    name: str = Field(..., max_length=100)
    icon_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInterestsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    icon_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReactions(BaseModel):
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    reaction_type: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    reaction_type: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    recipient_id: Union[int, float] = Field(...)
    actor_id: Optional[Union[int, float]]=None
    notification_type: str = Field(..., max_length=50)
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipient_id: Union[int, float] = Field(...)
    actor_id: Optional[Union[int, float]]=None
    notification_type: str = Field(..., max_length=50)
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCommentMentions(BaseModel):
    comment_id: Union[int, float] = Field(...)
    mentioned_user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommentMentionsId(BaseModel):
    id: str = Field(..., max_length=100)
    comment_id: Union[int, float] = Field(...)
    mentioned_user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStoryHighlightItems(BaseModel):
    highlight_id: Union[int, float] = Field(...)
    story_id: Union[int, float] = Field(...)
    position: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPollVotes(BaseModel):
    poll_option_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPollVotesId(BaseModel):
    id: str = Field(..., max_length=100)
    poll_option_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoryHighlightItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    highlight_id: Union[int, float] = Field(...)
    story_id: Union[int, float] = Field(...)
    position: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHashtags(BaseModel):
    tag: str = Field(..., max_length=100)
    post_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHashtagsId(BaseModel):
    id: str = Field(..., max_length=100)
    tag: str = Field(..., max_length=100)
    post_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPostMentions(BaseModel):
    post_id: Union[int, float] = Field(...)
    mentioned_user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostMentionsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    mentioned_user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationPreferences(BaseModel):
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    push_enabled: Union[int, float] = Field(...)
    in_app_enabled: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    push_enabled: Union[int, float] = Field(...)
    in_app_enabled: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPostMedia(BaseModel):
    post_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=20)
    position: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostMediaId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=20)
    position: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFollows(BaseModel):
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFollowsFollowerId(BaseModel):
    follower_id: str = Field(..., max_length=100)
    following_id: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostComments(BaseModel):
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    body: str = Field(..., max_length=100)
    parent_comment_id: Optional[Union[int, float]]=None
    like_count: Union[int, float] = Field(...)
    is_pinned: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommentsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    body: str = Field(..., max_length=100)
    parent_comment_id: Optional[Union[int, float]]=None
    like_count: Union[int, float] = Field(...)
    is_pinned: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStories(BaseModel):
    user_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=20)
    overlay_data: Optional[str]=None
    view_count: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=20)
    overlay_data: Optional[str]=None
    view_count: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCommentLikes(BaseModel):
    comment_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommentLikesId(BaseModel):
    id: str = Field(..., max_length=100)
    comment_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPollOptions(BaseModel):
    post_id: Union[int, float] = Field(...)
    option_text: str = Field(..., max_length=255)
    vote_count: Union[int, float] = Field(...)
    position: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPollOptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    option_text: str = Field(..., max_length=255)
    vote_count: Union[int, float] = Field(...)
    position: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    website_url: Optional[str]=None
    follower_count: Union[int, float] = Field(...)
    following_count: Union[int, float] = Field(...)
    post_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    website_url: Optional[str]=None
    follower_count: Union[int, float] = Field(...)
    following_count: Union[int, float] = Field(...)
    post_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStoryReactions(BaseModel):
    story_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    reaction_type: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoryReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    story_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    reaction_type: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStoryViews(BaseModel):
    story_id: Union[int, float] = Field(...)
    viewer_id: Union[int, float] = Field(...)
    viewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoryViewsId(BaseModel):
    id: str = Field(..., max_length=100)
    story_id: Union[int, float] = Field(...)
    viewer_id: Union[int, float] = Field(...)
    viewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStoryHighlights(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=100)
    cover_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoryHighlightsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=100)
    cover_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserInterests(BaseModel):
    user_id: Union[int, float] = Field(...)
    interest_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserInterestsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    interest_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPostHashtagsIdQueryParams(BaseModel):
    """Query parameter validation for get_post_hashtags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostHashtagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_post_hashtags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostsIdQueryParams(BaseModel):
    """Query parameter validation for get_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostsIdQueryParams(BaseModel):
    """Query parameter validation for delete_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPrivacySettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_privacy_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrivacySettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_privacy_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSavedPostsIdQueryParams(BaseModel):
    """Query parameter validation for get_saved_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSavedPostsIdQueryParams(BaseModel):
    """Query parameter validation for delete_saved_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInterestsIdQueryParams(BaseModel):
    """Query parameter validation for get_interests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInterestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_interests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoryHighlightItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_story_highlight_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommentMentionsIdQueryParams(BaseModel):
    """Query parameter validation for get_comment_mentions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPollVotesIdQueryParams(BaseModel):
    """Query parameter validation for get_poll_votes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommentMentionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_comment_mentions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePollVotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_poll_votes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoryHighlightItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_story_highlight_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHashtagsIdQueryParams(BaseModel):
    """Query parameter validation for get_hashtags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostMentionsIdQueryParams(BaseModel):
    """Query parameter validation for get_post_mentions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHashtagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_hashtags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostMentionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_post_mentions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostMediaIdQueryParams(BaseModel):
    """Query parameter validation for get_post_media_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostMediaIdQueryParams(BaseModel):
    """Query parameter validation for delete_post_media_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFollowsFollowerIdQueryParams(BaseModel):
    """Query parameter validation for get_follows_follower_id"""
    follower_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class DeleteFollowsFollowerIdQueryParams(BaseModel):
    """Query parameter validation for delete_follows_follower_id"""
    follower_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class GetCommentsIdQueryParams(BaseModel):
    """Query parameter validation for get_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_stories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_stories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommentLikesIdQueryParams(BaseModel):
    """Query parameter validation for get_comment_likes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommentLikesIdQueryParams(BaseModel):
    """Query parameter validation for delete_comment_likes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPollOptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_poll_options_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePollOptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_poll_options_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoryReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_story_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoryReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_story_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoryViewsIdQueryParams(BaseModel):
    """Query parameter validation for get_story_views_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoryViewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_story_views_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoryHighlightsIdQueryParams(BaseModel):
    """Query parameter validation for get_story_highlights_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoryHighlightsIdQueryParams(BaseModel):
    """Query parameter validation for delete_story_highlights_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserInterestsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_interests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserInterestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_interests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

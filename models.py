from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class CommentLikes(Base):
    __tablename__ = "comment_likes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    comment_id = Column(Integer)
    user_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CommentMentions(Base):
    __tablename__ = "comment_mentions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    comment_id = Column(Integer)
    mentioned_user_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Comments(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    user_id = Column(Integer)
    body = Column(String)
    parent_comment_id = Column(Integer, nullable=True)
    like_count = Column(Integer)
    is_pinned = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Follows(Base):
    __tablename__ = "follows"

    follower_id = Column(Integer, primary_key=True, autoincrement=True)
    following_id = Column(Integer, primary_key=True, autoincrement=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Hashtags(Base):
    __tablename__ = "hashtags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tag = Column(String)
    post_count = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Interests(Base):
    __tablename__ = "interests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    icon_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationPreferences(Base):
    __tablename__ = "notification_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    notification_type = Column(String)
    push_enabled = Column(Integer)
    in_app_enabled = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipient_id = Column(Integer)
    actor_id = Column(Integer, nullable=True)
    notification_type = Column(String)
    entity_type = Column(String, nullable=True)
    entity_id = Column(Integer, nullable=True)
    is_read = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PollOptions(Base):
    __tablename__ = "poll_options"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    option_text = Column(String)
    vote_count = Column(Integer)
    position = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PollVotes(Base):
    __tablename__ = "poll_votes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    poll_option_id = Column(Integer)
    user_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PostHashtags(Base):
    __tablename__ = "post_hashtags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    hashtag_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PostMedia(Base):
    __tablename__ = "post_media"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    media_url = Column(String)
    media_type = Column(String)
    position = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PostMentions(Base):
    __tablename__ = "post_mentions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    mentioned_user_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Posts(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    caption = Column(String, nullable=True)
    media_url = Column(String, nullable=True)
    content_type = Column(String)
    reaction_count = Column(Integer)
    comment_count = Column(Integer)
    share_count = Column(Integer)
    is_archived = Column(Integer)
    scheduled_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PrivacySettings(Base):
    __tablename__ = "privacy_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    is_private_account = Column(Integer)
    show_activity_status = Column(Integer)
    allow_story_replies = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String, nullable=True)
    bio = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    website_url = Column(String, nullable=True)
    follower_count = Column(Integer)
    following_count = Column(Integer)
    post_count = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reactions(Base):
    __tablename__ = "reactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    user_id = Column(Integer)
    reaction_type = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SavedPosts(Base):
    __tablename__ = "saved_posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    post_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Stories(Base):
    __tablename__ = "stories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    media_url = Column(String)
    media_type = Column(String)
    overlay_data = Column(String, nullable=True)
    view_count = Column(Integer)
    expires_at_dt = Column(DateTime, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StoryHighlightItems(Base):
    __tablename__ = "story_highlight_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    highlight_id = Column(Integer)
    story_id = Column(Integer)
    position = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StoryHighlights(Base):
    __tablename__ = "story_highlights"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    cover_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StoryReactions(Base):
    __tablename__ = "story_reactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    story_id = Column(Integer)
    user_id = Column(Integer)
    reaction_type = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StoryViews(Base):
    __tablename__ = "story_views"

    id = Column(Integer, primary_key=True, autoincrement=True)
    story_id = Column(Integer)
    viewer_id = Column(Integer)
    viewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserInterests(Base):
    __tablename__ = "user_interests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    interest_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))



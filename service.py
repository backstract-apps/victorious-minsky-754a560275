from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_posts(
    request: Request,
    db: Session,
):

    query = db.query(models.Posts)

    posts_all = query.all()
    posts_all = (
        [new_data.to_dict() for new_data in posts_all] if posts_all else posts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_all": posts_all},
    }
    return res


async def get_follows(
    request: Request,
    db: Session,
):

    query = db.query(models.Follows)

    follows_all = query.all()
    follows_all = (
        [new_data.to_dict() for new_data in follows_all] if follows_all else follows_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_all": follows_all},
    }
    return res


async def get_stories(
    request: Request,
    db: Session,
):

    query = db.query(models.Stories)

    stories_all = query.all()
    stories_all = (
        [new_data.to_dict() for new_data in stories_all] if stories_all else stories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_all": stories_all},
    }
    return res


async def get_post_hashtags(
    request: Request,
    db: Session,
):

    query = db.query(models.PostHashtags)

    post_hashtags_all = query.all()
    post_hashtags_all = (
        [new_data.to_dict() for new_data in post_hashtags_all]
        if post_hashtags_all
        else post_hashtags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_hashtags_all": post_hashtags_all},
    }
    return res


async def get_post_hashtags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostHashtags)
    query = query.filter(and_(models.PostHashtags.id == id))

    post_hashtags_one = query.first()

    post_hashtags_one = (
        (
            post_hashtags_one.to_dict()
            if hasattr(post_hashtags_one, "to_dict")
            else vars(post_hashtags_one)
        )
        if post_hashtags_one
        else post_hashtags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_hashtags_one": post_hashtags_one},
    }
    return res


async def get_interests(
    request: Request,
    db: Session,
):

    query = db.query(models.Interests)

    interests_all = query.all()
    interests_all = (
        [new_data.to_dict() for new_data in interests_all]
        if interests_all
        else interests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"interests_all": interests_all},
    }
    return res


async def post_post_hashtags(
    request: Request,
    db: Session,
    raw_data: schemas.PostPostHashtags,
):
    post_id: Union[int, float] = raw_data.post_id
    hashtag_id: Union[int, float] = raw_data.hashtag_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "hashtag_id": hashtag_id,
        "created_at_dt": created_at_dt,
    }
    new_post_hashtags = models.PostHashtags(**record_to_be_added)
    db.add(new_post_hashtags)
    db.commit()
    db.refresh(new_post_hashtags)
    post_hashtags_inserted_record = new_post_hashtags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_hashtags_inserted_record": post_hashtags_inserted_record},
    }
    return res


async def put_post_hashtags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostHashtagsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    hashtag_id: Union[int, float] = raw_data.hashtag_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PostHashtags)
    query = query.filter(and_(models.PostHashtags.id == id))
    post_hashtags_edited_record = query.first()

    if post_hashtags_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "hashtag_id": hashtag_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(post_hashtags_edited_record, key, value)

        db.commit()

        db.refresh(post_hashtags_edited_record)

        post_hashtags_edited_record = (
            post_hashtags_edited_record.to_dict()
            if hasattr(post_hashtags_edited_record, "to_dict")
            else vars(post_hashtags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_hashtags_edited_record": post_hashtags_edited_record},
    }
    return res


async def delete_post_hashtags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostHashtags)
    query = query.filter(and_(models.PostHashtags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        post_hashtags_deleted = record_to_delete.to_dict()
    else:
        post_hashtags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_hashtags_deleted": post_hashtags_deleted},
    }
    return res


async def get_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    posts_one = query.first()

    posts_one = (
        (posts_one.to_dict() if hasattr(posts_one, "to_dict") else vars(posts_one))
        if posts_one
        else posts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_one": posts_one},
    }
    return res


async def post_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostPosts,
):
    user_id: Union[int, float] = raw_data.user_id
    caption: str = raw_data.caption
    media_url: str = raw_data.media_url
    content_type: str = raw_data.content_type
    reaction_count: Union[int, float] = raw_data.reaction_count
    comment_count: Union[int, float] = raw_data.comment_count
    share_count: Union[int, float] = raw_data.share_count
    is_archived: Union[int, float] = raw_data.is_archived
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "caption": caption,
        "user_id": user_id,
        "media_url": media_url,
        "is_archived": is_archived,
        "share_count": share_count,
        "content_type": content_type,
        "comment_count": comment_count,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "reaction_count": reaction_count,
        "scheduled_at_dt": scheduled_at_dt,
    }
    new_posts = models.Posts(**record_to_be_added)
    db.add(new_posts)
    db.commit()
    db.refresh(new_posts)
    posts_inserted_record = new_posts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_inserted_record": posts_inserted_record},
    }
    return res


async def put_posts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    caption: str = raw_data.caption
    media_url: str = raw_data.media_url
    content_type: str = raw_data.content_type
    reaction_count: Union[int, float] = raw_data.reaction_count
    comment_count: Union[int, float] = raw_data.comment_count
    share_count: Union[int, float] = raw_data.share_count
    is_archived: Union[int, float] = raw_data.is_archived
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))
    posts_edited_record = query.first()

    if posts_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "user_id": user_id,
            "media_url": media_url,
            "is_archived": is_archived,
            "share_count": share_count,
            "content_type": content_type,
            "comment_count": comment_count,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "reaction_count": reaction_count,
            "scheduled_at_dt": scheduled_at_dt,
        }.items():
            setattr(posts_edited_record, key, value)

        db.commit()

        db.refresh(posts_edited_record)

        posts_edited_record = (
            posts_edited_record.to_dict()
            if hasattr(posts_edited_record, "to_dict")
            else vars(posts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_edited_record": posts_edited_record},
    }
    return res


async def delete_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        posts_deleted = record_to_delete.to_dict()
    else:
        posts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_deleted": posts_deleted},
    }
    return res


async def get_privacy_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.PrivacySettings)

    privacy_settings_all = query.all()
    privacy_settings_all = (
        [new_data.to_dict() for new_data in privacy_settings_all]
        if privacy_settings_all
        else privacy_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"privacy_settings_all": privacy_settings_all},
    }
    return res


async def get_privacy_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrivacySettings)
    query = query.filter(and_(models.PrivacySettings.id == id))

    privacy_settings_one = query.first()

    privacy_settings_one = (
        (
            privacy_settings_one.to_dict()
            if hasattr(privacy_settings_one, "to_dict")
            else vars(privacy_settings_one)
        )
        if privacy_settings_one
        else privacy_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"privacy_settings_one": privacy_settings_one},
    }
    return res


async def post_privacy_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrivacySettings,
):
    user_id: Union[int, float] = raw_data.user_id
    is_private_account: Union[int, float] = raw_data.is_private_account
    show_activity_status: Union[int, float] = raw_data.show_activity_status
    allow_story_replies: Union[int, float] = raw_data.allow_story_replies
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "is_private_account": is_private_account,
        "allow_story_replies": allow_story_replies,
        "show_activity_status": show_activity_status,
    }
    new_privacy_settings = models.PrivacySettings(**record_to_be_added)
    db.add(new_privacy_settings)
    db.commit()
    db.refresh(new_privacy_settings)
    privacy_settings_inserted_record = new_privacy_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"privacy_settings_inserted_record": privacy_settings_inserted_record},
    }
    return res


async def put_privacy_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrivacySettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    is_private_account: Union[int, float] = raw_data.is_private_account
    show_activity_status: Union[int, float] = raw_data.show_activity_status
    allow_story_replies: Union[int, float] = raw_data.allow_story_replies
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PrivacySettings)
    query = query.filter(and_(models.PrivacySettings.id == id))
    privacy_settings_edited_record = query.first()

    if privacy_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "is_private_account": is_private_account,
            "allow_story_replies": allow_story_replies,
            "show_activity_status": show_activity_status,
        }.items():
            setattr(privacy_settings_edited_record, key, value)

        db.commit()

        db.refresh(privacy_settings_edited_record)

        privacy_settings_edited_record = (
            privacy_settings_edited_record.to_dict()
            if hasattr(privacy_settings_edited_record, "to_dict")
            else vars(privacy_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"privacy_settings_edited_record": privacy_settings_edited_record},
    }
    return res


async def delete_privacy_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrivacySettings)
    query = query.filter(and_(models.PrivacySettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        privacy_settings_deleted = record_to_delete.to_dict()
    else:
        privacy_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"privacy_settings_deleted": privacy_settings_deleted},
    }
    return res


async def get_saved_posts(
    request: Request,
    db: Session,
):

    query = db.query(models.SavedPosts)

    saved_posts_all = query.all()
    saved_posts_all = (
        [new_data.to_dict() for new_data in saved_posts_all]
        if saved_posts_all
        else saved_posts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_posts_all": saved_posts_all},
    }
    return res


async def get_saved_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedPosts)
    query = query.filter(and_(models.SavedPosts.id == id))

    saved_posts_one = query.first()

    saved_posts_one = (
        (
            saved_posts_one.to_dict()
            if hasattr(saved_posts_one, "to_dict")
            else vars(saved_posts_one)
        )
        if saved_posts_one
        else saved_posts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_posts_one": saved_posts_one},
    }
    return res


async def post_saved_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavedPosts,
):
    user_id: Union[int, float] = raw_data.user_id
    post_id: Union[int, float] = raw_data.post_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_saved_posts = models.SavedPosts(**record_to_be_added)
    db.add(new_saved_posts)
    db.commit()
    db.refresh(new_saved_posts)
    saved_posts_inserted_record = new_saved_posts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_posts_inserted_record": saved_posts_inserted_record},
    }
    return res


async def put_saved_posts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSavedPostsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    post_id: Union[int, float] = raw_data.post_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SavedPosts)
    query = query.filter(and_(models.SavedPosts.id == id))
    saved_posts_edited_record = query.first()

    if saved_posts_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(saved_posts_edited_record, key, value)

        db.commit()

        db.refresh(saved_posts_edited_record)

        saved_posts_edited_record = (
            saved_posts_edited_record.to_dict()
            if hasattr(saved_posts_edited_record, "to_dict")
            else vars(saved_posts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_posts_edited_record": saved_posts_edited_record},
    }
    return res


async def delete_saved_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedPosts)
    query = query.filter(and_(models.SavedPosts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        saved_posts_deleted = record_to_delete.to_dict()
    else:
        saved_posts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_posts_deleted": saved_posts_deleted},
    }
    return res


async def get_interests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Interests)
    query = query.filter(and_(models.Interests.id == id))

    interests_one = query.first()

    interests_one = (
        (
            interests_one.to_dict()
            if hasattr(interests_one, "to_dict")
            else vars(interests_one)
        )
        if interests_one
        else interests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"interests_one": interests_one},
    }
    return res


async def post_interests(
    request: Request,
    db: Session,
    raw_data: schemas.PostInterests,
):
    name: str = raw_data.name
    icon_url: str = raw_data.icon_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "icon_url": icon_url,
        "created_at_dt": created_at_dt,
    }
    new_interests = models.Interests(**record_to_be_added)
    db.add(new_interests)
    db.commit()
    db.refresh(new_interests)
    interests_inserted_record = new_interests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"interests_inserted_record": interests_inserted_record},
    }
    return res


async def put_interests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInterestsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    icon_url: str = raw_data.icon_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Interests)
    query = query.filter(and_(models.Interests.id == id))
    interests_edited_record = query.first()

    if interests_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "icon_url": icon_url,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(interests_edited_record, key, value)

        db.commit()

        db.refresh(interests_edited_record)

        interests_edited_record = (
            interests_edited_record.to_dict()
            if hasattr(interests_edited_record, "to_dict")
            else vars(interests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"interests_edited_record": interests_edited_record},
    }
    return res


async def delete_interests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Interests)
    query = query.filter(and_(models.Interests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        interests_deleted = record_to_delete.to_dict()
    else:
        interests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"interests_deleted": interests_deleted},
    }
    return res


async def get_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.Reactions)

    reactions_all = query.all()
    reactions_all = (
        [new_data.to_dict() for new_data in reactions_all]
        if reactions_all
        else reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_all": reactions_all},
    }
    return res


async def get_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))

    reactions_one = query.first()

    reactions_one = (
        (
            reactions_one.to_dict()
            if hasattr(reactions_one, "to_dict")
            else vars(reactions_one)
        )
        if reactions_one
        else reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_one": reactions_one},
    }
    return res


async def post_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostReactions,
):
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    reaction_type: str = raw_data.reaction_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "reaction_type": reaction_type,
    }
    new_reactions = models.Reactions(**record_to_be_added)
    db.add(new_reactions)
    db.commit()
    db.refresh(new_reactions)
    reactions_inserted_record = new_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_inserted_record": reactions_inserted_record},
    }
    return res


async def put_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReactionsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    reaction_type: str = raw_data.reaction_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))
    reactions_edited_record = query.first()

    if reactions_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "reaction_type": reaction_type,
        }.items():
            setattr(reactions_edited_record, key, value)

        db.commit()

        db.refresh(reactions_edited_record)

        reactions_edited_record = (
            reactions_edited_record.to_dict()
            if hasattr(reactions_edited_record, "to_dict")
            else vars(reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_edited_record": reactions_edited_record},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_post_media(
    request: Request,
    db: Session,
):

    query = db.query(models.PostMedia)

    post_media_all = query.all()
    post_media_all = (
        [new_data.to_dict() for new_data in post_media_all]
        if post_media_all
        else post_media_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_media_all": post_media_all},
    }
    return res


async def delete_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reactions_deleted = record_to_delete.to_dict()
    else:
        reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_deleted": reactions_deleted},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    recipient_id: Union[int, float] = raw_data.recipient_id
    actor_id: Union[int, float] = raw_data.actor_id
    notification_type: str = raw_data.notification_type
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "actor_id": actor_id,
        "entity_id": entity_id,
        "entity_type": entity_type,
        "recipient_id": recipient_id,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    recipient_id: Union[int, float] = raw_data.recipient_id
    actor_id: Union[int, float] = raw_data.actor_id
    notification_type: str = raw_data.notification_type
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "actor_id": actor_id,
            "entity_id": entity_id,
            "entity_type": entity_type,
            "recipient_id": recipient_id,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_story_highlight_items(
    request: Request,
    db: Session,
):

    query = db.query(models.StoryHighlightItems)

    story_highlight_items_all = query.all()
    story_highlight_items_all = (
        [new_data.to_dict() for new_data in story_highlight_items_all]
        if story_highlight_items_all
        else story_highlight_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlight_items_all": story_highlight_items_all},
    }
    return res


async def get_story_highlight_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryHighlightItems)
    query = query.filter(and_(models.StoryHighlightItems.id == id))

    story_highlight_items_one = query.first()

    story_highlight_items_one = (
        (
            story_highlight_items_one.to_dict()
            if hasattr(story_highlight_items_one, "to_dict")
            else vars(story_highlight_items_one)
        )
        if story_highlight_items_one
        else story_highlight_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlight_items_one": story_highlight_items_one},
    }
    return res


async def get_comment_mentions(
    request: Request,
    db: Session,
):

    query = db.query(models.CommentMentions)

    comment_mentions_all = query.all()
    comment_mentions_all = (
        [new_data.to_dict() for new_data in comment_mentions_all]
        if comment_mentions_all
        else comment_mentions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_mentions_all": comment_mentions_all},
    }
    return res


async def get_comment_mentions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommentMentions)
    query = query.filter(and_(models.CommentMentions.id == id))

    comment_mentions_one = query.first()

    comment_mentions_one = (
        (
            comment_mentions_one.to_dict()
            if hasattr(comment_mentions_one, "to_dict")
            else vars(comment_mentions_one)
        )
        if comment_mentions_one
        else comment_mentions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_mentions_one": comment_mentions_one},
    }
    return res


async def get_poll_votes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PollVotes)
    query = query.filter(and_(models.PollVotes.id == id))

    poll_votes_one = query.first()

    poll_votes_one = (
        (
            poll_votes_one.to_dict()
            if hasattr(poll_votes_one, "to_dict")
            else vars(poll_votes_one)
        )
        if poll_votes_one
        else poll_votes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"poll_votes_one": poll_votes_one},
    }
    return res


async def post_comment_mentions(
    request: Request,
    db: Session,
    raw_data: schemas.PostCommentMentions,
):
    comment_id: Union[int, float] = raw_data.comment_id
    mentioned_user_id: Union[int, float] = raw_data.mentioned_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "comment_id": comment_id,
        "created_at_dt": created_at_dt,
        "mentioned_user_id": mentioned_user_id,
    }
    new_comment_mentions = models.CommentMentions(**record_to_be_added)
    db.add(new_comment_mentions)
    db.commit()
    db.refresh(new_comment_mentions)
    comment_mentions_inserted_record = new_comment_mentions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_mentions_inserted_record": comment_mentions_inserted_record},
    }
    return res


async def put_comment_mentions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommentMentionsId,
):
    id: str = raw_data.id
    comment_id: Union[int, float] = raw_data.comment_id
    mentioned_user_id: Union[int, float] = raw_data.mentioned_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CommentMentions)
    query = query.filter(and_(models.CommentMentions.id == id))
    comment_mentions_edited_record = query.first()

    if comment_mentions_edited_record:
        for key, value in {
            "id": id,
            "comment_id": comment_id,
            "created_at_dt": created_at_dt,
            "mentioned_user_id": mentioned_user_id,
        }.items():
            setattr(comment_mentions_edited_record, key, value)

        db.commit()

        db.refresh(comment_mentions_edited_record)

        comment_mentions_edited_record = (
            comment_mentions_edited_record.to_dict()
            if hasattr(comment_mentions_edited_record, "to_dict")
            else vars(comment_mentions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_mentions_edited_record": comment_mentions_edited_record},
    }
    return res


async def delete_comment_mentions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommentMentions)
    query = query.filter(and_(models.CommentMentions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        comment_mentions_deleted = record_to_delete.to_dict()
    else:
        comment_mentions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_mentions_deleted": comment_mentions_deleted},
    }
    return res


async def get_poll_votes(
    request: Request,
    db: Session,
):

    query = db.query(models.PollVotes)

    poll_votes_all = query.all()
    poll_votes_all = (
        [new_data.to_dict() for new_data in poll_votes_all]
        if poll_votes_all
        else poll_votes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"poll_votes_all": poll_votes_all},
    }
    return res


async def post_story_highlight_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostStoryHighlightItems,
):
    highlight_id: Union[int, float] = raw_data.highlight_id
    story_id: Union[int, float] = raw_data.story_id
    position: Union[int, float] = raw_data.position
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "position": position,
        "story_id": story_id,
        "highlight_id": highlight_id,
        "created_at_dt": created_at_dt,
    }
    new_story_highlight_items = models.StoryHighlightItems(**record_to_be_added)
    db.add(new_story_highlight_items)
    db.commit()
    db.refresh(new_story_highlight_items)
    story_highlight_items_inserted_record = new_story_highlight_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "story_highlight_items_inserted_record": story_highlight_items_inserted_record
        },
    }
    return res


async def post_poll_votes(
    request: Request,
    db: Session,
    raw_data: schemas.PostPollVotes,
):
    poll_option_id: Union[int, float] = raw_data.poll_option_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "poll_option_id": poll_option_id,
    }
    new_poll_votes = models.PollVotes(**record_to_be_added)
    db.add(new_poll_votes)
    db.commit()
    db.refresh(new_poll_votes)
    poll_votes_inserted_record = new_poll_votes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"poll_votes_inserted_record": poll_votes_inserted_record},
    }
    return res


async def put_poll_votes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPollVotesId,
):
    id: str = raw_data.id
    poll_option_id: Union[int, float] = raw_data.poll_option_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PollVotes)
    query = query.filter(and_(models.PollVotes.id == id))
    poll_votes_edited_record = query.first()

    if poll_votes_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "poll_option_id": poll_option_id,
        }.items():
            setattr(poll_votes_edited_record, key, value)

        db.commit()

        db.refresh(poll_votes_edited_record)

        poll_votes_edited_record = (
            poll_votes_edited_record.to_dict()
            if hasattr(poll_votes_edited_record, "to_dict")
            else vars(poll_votes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"poll_votes_edited_record": poll_votes_edited_record},
    }
    return res


async def delete_poll_votes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PollVotes)
    query = query.filter(and_(models.PollVotes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        poll_votes_deleted = record_to_delete.to_dict()
    else:
        poll_votes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"poll_votes_deleted": poll_votes_deleted},
    }
    return res


async def get_story_views(
    request: Request,
    db: Session,
):

    query = db.query(models.StoryViews)

    story_views_all = query.all()
    story_views_all = (
        [new_data.to_dict() for new_data in story_views_all]
        if story_views_all
        else story_views_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_views_all": story_views_all},
    }
    return res


async def get_story_highlights(
    request: Request,
    db: Session,
):

    query = db.query(models.StoryHighlights)

    story_highlights_all = query.all()
    story_highlights_all = (
        [new_data.to_dict() for new_data in story_highlights_all]
        if story_highlights_all
        else story_highlights_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlights_all": story_highlights_all},
    }
    return res


async def put_story_highlight_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoryHighlightItemsId,
):
    id: str = raw_data.id
    highlight_id: Union[int, float] = raw_data.highlight_id
    story_id: Union[int, float] = raw_data.story_id
    position: Union[int, float] = raw_data.position
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StoryHighlightItems)
    query = query.filter(and_(models.StoryHighlightItems.id == id))
    story_highlight_items_edited_record = query.first()

    if story_highlight_items_edited_record:
        for key, value in {
            "id": id,
            "position": position,
            "story_id": story_id,
            "highlight_id": highlight_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(story_highlight_items_edited_record, key, value)

        db.commit()

        db.refresh(story_highlight_items_edited_record)

        story_highlight_items_edited_record = (
            story_highlight_items_edited_record.to_dict()
            if hasattr(story_highlight_items_edited_record, "to_dict")
            else vars(story_highlight_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "story_highlight_items_edited_record": story_highlight_items_edited_record
        },
    }
    return res


async def delete_story_highlight_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryHighlightItems)
    query = query.filter(and_(models.StoryHighlightItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        story_highlight_items_deleted = record_to_delete.to_dict()
    else:
        story_highlight_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlight_items_deleted": story_highlight_items_deleted},
    }
    return res


async def get_hashtags(
    request: Request,
    db: Session,
):

    query = db.query(models.Hashtags)

    hashtags_all = query.all()
    hashtags_all = (
        [new_data.to_dict() for new_data in hashtags_all]
        if hashtags_all
        else hashtags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hashtags_all": hashtags_all},
    }
    return res


async def get_hashtags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Hashtags)
    query = query.filter(and_(models.Hashtags.id == id))

    hashtags_one = query.first()

    hashtags_one = (
        (
            hashtags_one.to_dict()
            if hasattr(hashtags_one, "to_dict")
            else vars(hashtags_one)
        )
        if hashtags_one
        else hashtags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hashtags_one": hashtags_one},
    }
    return res


async def get_post_mentions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostMentions)
    query = query.filter(and_(models.PostMentions.id == id))

    post_mentions_one = query.first()

    post_mentions_one = (
        (
            post_mentions_one.to_dict()
            if hasattr(post_mentions_one, "to_dict")
            else vars(post_mentions_one)
        )
        if post_mentions_one
        else post_mentions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_mentions_one": post_mentions_one},
    }
    return res


async def post_hashtags(
    request: Request,
    db: Session,
    raw_data: schemas.PostHashtags,
):
    tag: str = raw_data.tag
    post_count: Union[int, float] = raw_data.post_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tag": tag,
        "post_count": post_count,
        "created_at_dt": created_at_dt,
    }
    new_hashtags = models.Hashtags(**record_to_be_added)
    db.add(new_hashtags)
    db.commit()
    db.refresh(new_hashtags)
    hashtags_inserted_record = new_hashtags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hashtags_inserted_record": hashtags_inserted_record},
    }
    return res


async def put_hashtags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHashtagsId,
):
    id: str = raw_data.id
    tag: str = raw_data.tag
    post_count: Union[int, float] = raw_data.post_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Hashtags)
    query = query.filter(and_(models.Hashtags.id == id))
    hashtags_edited_record = query.first()

    if hashtags_edited_record:
        for key, value in {
            "id": id,
            "tag": tag,
            "post_count": post_count,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(hashtags_edited_record, key, value)

        db.commit()

        db.refresh(hashtags_edited_record)

        hashtags_edited_record = (
            hashtags_edited_record.to_dict()
            if hasattr(hashtags_edited_record, "to_dict")
            else vars(hashtags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hashtags_edited_record": hashtags_edited_record},
    }
    return res


async def delete_hashtags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Hashtags)
    query = query.filter(and_(models.Hashtags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hashtags_deleted = record_to_delete.to_dict()
    else:
        hashtags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hashtags_deleted": hashtags_deleted},
    }
    return res


async def get_post_mentions(
    request: Request,
    db: Session,
):

    query = db.query(models.PostMentions)

    post_mentions_all = query.all()
    post_mentions_all = (
        [new_data.to_dict() for new_data in post_mentions_all]
        if post_mentions_all
        else post_mentions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_mentions_all": post_mentions_all},
    }
    return res


async def get_notification_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationPreferences)

    notification_preferences_all = query.all()
    notification_preferences_all = (
        [new_data.to_dict() for new_data in notification_preferences_all]
        if notification_preferences_all
        else notification_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_all": notification_preferences_all},
    }
    return res


async def post_post_mentions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPostMentions,
):
    post_id: Union[int, float] = raw_data.post_id
    mentioned_user_id: Union[int, float] = raw_data.mentioned_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "created_at_dt": created_at_dt,
        "mentioned_user_id": mentioned_user_id,
    }
    new_post_mentions = models.PostMentions(**record_to_be_added)
    db.add(new_post_mentions)
    db.commit()
    db.refresh(new_post_mentions)
    post_mentions_inserted_record = new_post_mentions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_mentions_inserted_record": post_mentions_inserted_record},
    }
    return res


async def put_post_mentions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostMentionsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    mentioned_user_id: Union[int, float] = raw_data.mentioned_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PostMentions)
    query = query.filter(and_(models.PostMentions.id == id))
    post_mentions_edited_record = query.first()

    if post_mentions_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "created_at_dt": created_at_dt,
            "mentioned_user_id": mentioned_user_id,
        }.items():
            setattr(post_mentions_edited_record, key, value)

        db.commit()

        db.refresh(post_mentions_edited_record)

        post_mentions_edited_record = (
            post_mentions_edited_record.to_dict()
            if hasattr(post_mentions_edited_record, "to_dict")
            else vars(post_mentions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_mentions_edited_record": post_mentions_edited_record},
    }
    return res


async def delete_post_mentions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostMentions)
    query = query.filter(and_(models.PostMentions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        post_mentions_deleted = record_to_delete.to_dict()
    else:
        post_mentions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_mentions_deleted": post_mentions_deleted},
    }
    return res


async def get_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    notification_preferences_one = query.first()

    notification_preferences_one = (
        (
            notification_preferences_one.to_dict()
            if hasattr(notification_preferences_one, "to_dict")
            else vars(notification_preferences_one)
        )
        if notification_preferences_one
        else notification_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_one": notification_preferences_one},
    }
    return res


async def post_notification_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    push_enabled: Union[int, float] = raw_data.push_enabled
    in_app_enabled: Union[int, float] = raw_data.in_app_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "push_enabled": push_enabled,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "in_app_enabled": in_app_enabled,
        "notification_type": notification_type,
    }
    new_notification_preferences = models.NotificationPreferences(**record_to_be_added)
    db.add(new_notification_preferences)
    db.commit()
    db.refresh(new_notification_preferences)
    notification_preferences_inserted_record = new_notification_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_inserted_record": notification_preferences_inserted_record
        },
    }
    return res


async def put_notification_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    push_enabled: Union[int, float] = raw_data.push_enabled
    in_app_enabled: Union[int, float] = raw_data.in_app_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))
    notification_preferences_edited_record = query.first()

    if notification_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "push_enabled": push_enabled,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "in_app_enabled": in_app_enabled,
            "notification_type": notification_type,
        }.items():
            setattr(notification_preferences_edited_record, key, value)

        db.commit()

        db.refresh(notification_preferences_edited_record)

        notification_preferences_edited_record = (
            notification_preferences_edited_record.to_dict()
            if hasattr(notification_preferences_edited_record, "to_dict")
            else vars(notification_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_edited_record": notification_preferences_edited_record
        },
    }
    return res


async def delete_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_preferences_deleted = record_to_delete.to_dict()
    else:
        notification_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_deleted": notification_preferences_deleted},
    }
    return res


async def get_post_media_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostMedia)
    query = query.filter(and_(models.PostMedia.id == id))

    post_media_one = query.first()

    post_media_one = (
        (
            post_media_one.to_dict()
            if hasattr(post_media_one, "to_dict")
            else vars(post_media_one)
        )
        if post_media_one
        else post_media_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_media_one": post_media_one},
    }
    return res


async def post_post_media(
    request: Request,
    db: Session,
    raw_data: schemas.PostPostMedia,
):
    post_id: Union[int, float] = raw_data.post_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    position: Union[int, float] = raw_data.position
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "position": position,
        "media_url": media_url,
        "media_type": media_type,
        "created_at_dt": created_at_dt,
    }
    new_post_media = models.PostMedia(**record_to_be_added)
    db.add(new_post_media)
    db.commit()
    db.refresh(new_post_media)
    post_media_inserted_record = new_post_media.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_media_inserted_record": post_media_inserted_record},
    }
    return res


async def put_post_media_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostMediaId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    position: Union[int, float] = raw_data.position
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PostMedia)
    query = query.filter(and_(models.PostMedia.id == id))
    post_media_edited_record = query.first()

    if post_media_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "position": position,
            "media_url": media_url,
            "media_type": media_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(post_media_edited_record, key, value)

        db.commit()

        db.refresh(post_media_edited_record)

        post_media_edited_record = (
            post_media_edited_record.to_dict()
            if hasattr(post_media_edited_record, "to_dict")
            else vars(post_media_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_media_edited_record": post_media_edited_record},
    }
    return res


async def delete_post_media_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostMedia)
    query = query.filter(and_(models.PostMedia.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        post_media_deleted = record_to_delete.to_dict()
    else:
        post_media_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_media_deleted": post_media_deleted},
    }
    return res


async def get_follows_follower_id(
    request: Request,
    db: Session,
    follower_id: Union[int, float],
):

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.follower_id == follower_id))

    follows_one = query.first()

    follows_one = (
        (
            follows_one.to_dict()
            if hasattr(follows_one, "to_dict")
            else vars(follows_one)
        )
        if follows_one
        else follows_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_one": follows_one},
    }
    return res


async def post_follows(
    request: Request,
    db: Session,
    raw_data: schemas.PostFollows,
):
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {"created_at_dt": created_at_dt}
    new_follows = models.Follows(**record_to_be_added)
    db.add(new_follows)
    db.commit()
    db.refresh(new_follows)
    follows_inserted_record = new_follows.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_inserted_record": follows_inserted_record},
    }
    return res


async def put_follows_follower_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFollowsFollowerId,
):
    follower_id: str = raw_data.follower_id
    following_id: str = raw_data.following_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.follower_id == follower_id))
    follows_edited_record = query.first()

    if follows_edited_record:
        for key, value in {
            "follower_id": follower_id,
            "following_id": following_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(follows_edited_record, key, value)

        db.commit()

        db.refresh(follows_edited_record)

        follows_edited_record = (
            follows_edited_record.to_dict()
            if hasattr(follows_edited_record, "to_dict")
            else vars(follows_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_edited_record": follows_edited_record},
    }
    return res


async def delete_follows_follower_id(
    request: Request,
    db: Session,
    follower_id: Union[int, float],
):

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.follower_id == follower_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        follows_deleted = record_to_delete.to_dict()
    else:
        follows_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_deleted": follows_deleted},
    }
    return res


async def get_comments(
    request: Request,
    db: Session,
):

    query = db.query(models.Comments)

    comments_all = query.all()
    comments_all = (
        [new_data.to_dict() for new_data in comments_all]
        if comments_all
        else comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_all": comments_all},
    }
    return res


async def get_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    comments_one = query.first()

    comments_one = (
        (
            comments_one.to_dict()
            if hasattr(comments_one, "to_dict")
            else vars(comments_one)
        )
        if comments_one
        else comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_one": comments_one},
    }
    return res


async def post_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostComments,
):
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    body: str = raw_data.body
    parent_comment_id: Union[int, float] = raw_data.parent_comment_id
    like_count: Union[int, float] = raw_data.like_count
    is_pinned: Union[int, float] = raw_data.is_pinned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "body": body,
        "post_id": post_id,
        "user_id": user_id,
        "is_pinned": is_pinned,
        "like_count": like_count,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "parent_comment_id": parent_comment_id,
    }
    new_comments = models.Comments(**record_to_be_added)
    db.add(new_comments)
    db.commit()
    db.refresh(new_comments)
    comments_inserted_record = new_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_inserted_record": comments_inserted_record},
    }
    return res


async def put_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommentsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    body: str = raw_data.body
    parent_comment_id: Union[int, float] = raw_data.parent_comment_id
    like_count: Union[int, float] = raw_data.like_count
    is_pinned: Union[int, float] = raw_data.is_pinned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))
    comments_edited_record = query.first()

    if comments_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "post_id": post_id,
            "user_id": user_id,
            "is_pinned": is_pinned,
            "like_count": like_count,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "parent_comment_id": parent_comment_id,
        }.items():
            setattr(comments_edited_record, key, value)

        db.commit()

        db.refresh(comments_edited_record)

        comments_edited_record = (
            comments_edited_record.to_dict()
            if hasattr(comments_edited_record, "to_dict")
            else vars(comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_edited_record": comments_edited_record},
    }
    return res


async def delete_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        comments_deleted = record_to_delete.to_dict()
    else:
        comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_deleted": comments_deleted},
    }
    return res


async def get_stories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))

    stories_one = query.first()

    stories_one = (
        (
            stories_one.to_dict()
            if hasattr(stories_one, "to_dict")
            else vars(stories_one)
        )
        if stories_one
        else stories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_one": stories_one},
    }
    return res


async def post_stories(
    request: Request,
    db: Session,
    raw_data: schemas.PostStories,
):
    user_id: Union[int, float] = raw_data.user_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    overlay_data: str = raw_data.overlay_data
    view_count: Union[int, float] = raw_data.view_count
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "media_url": media_url,
        "media_type": media_type,
        "view_count": view_count,
        "overlay_data": overlay_data,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_stories = models.Stories(**record_to_be_added)
    db.add(new_stories)
    db.commit()
    db.refresh(new_stories)
    stories_inserted_record = new_stories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_inserted_record": stories_inserted_record},
    }
    return res


async def put_stories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    overlay_data: str = raw_data.overlay_data
    view_count: Union[int, float] = raw_data.view_count
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))
    stories_edited_record = query.first()

    if stories_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "media_url": media_url,
            "media_type": media_type,
            "view_count": view_count,
            "overlay_data": overlay_data,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(stories_edited_record, key, value)

        db.commit()

        db.refresh(stories_edited_record)

        stories_edited_record = (
            stories_edited_record.to_dict()
            if hasattr(stories_edited_record, "to_dict")
            else vars(stories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_edited_record": stories_edited_record},
    }
    return res


async def delete_stories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stories_deleted = record_to_delete.to_dict()
    else:
        stories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_deleted": stories_deleted},
    }
    return res


async def get_comment_likes(
    request: Request,
    db: Session,
):

    query = db.query(models.CommentLikes)

    comment_likes_all = query.all()
    comment_likes_all = (
        [new_data.to_dict() for new_data in comment_likes_all]
        if comment_likes_all
        else comment_likes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_likes_all": comment_likes_all},
    }
    return res


async def get_comment_likes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommentLikes)
    query = query.filter(and_(models.CommentLikes.id == id))

    comment_likes_one = query.first()

    comment_likes_one = (
        (
            comment_likes_one.to_dict()
            if hasattr(comment_likes_one, "to_dict")
            else vars(comment_likes_one)
        )
        if comment_likes_one
        else comment_likes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_likes_one": comment_likes_one},
    }
    return res


async def post_comment_likes(
    request: Request,
    db: Session,
    raw_data: schemas.PostCommentLikes,
):
    comment_id: Union[int, float] = raw_data.comment_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "comment_id": comment_id,
        "created_at_dt": created_at_dt,
    }
    new_comment_likes = models.CommentLikes(**record_to_be_added)
    db.add(new_comment_likes)
    db.commit()
    db.refresh(new_comment_likes)
    comment_likes_inserted_record = new_comment_likes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_likes_inserted_record": comment_likes_inserted_record},
    }
    return res


async def put_comment_likes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommentLikesId,
):
    id: str = raw_data.id
    comment_id: Union[int, float] = raw_data.comment_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CommentLikes)
    query = query.filter(and_(models.CommentLikes.id == id))
    comment_likes_edited_record = query.first()

    if comment_likes_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "comment_id": comment_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(comment_likes_edited_record, key, value)

        db.commit()

        db.refresh(comment_likes_edited_record)

        comment_likes_edited_record = (
            comment_likes_edited_record.to_dict()
            if hasattr(comment_likes_edited_record, "to_dict")
            else vars(comment_likes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_likes_edited_record": comment_likes_edited_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def delete_comment_likes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommentLikes)
    query = query.filter(and_(models.CommentLikes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        comment_likes_deleted = record_to_delete.to_dict()
    else:
        comment_likes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_likes_deleted": comment_likes_deleted},
    }
    return res


async def get_poll_options(
    request: Request,
    db: Session,
):

    query = db.query(models.PollOptions)

    poll_options_all = query.all()
    poll_options_all = (
        [new_data.to_dict() for new_data in poll_options_all]
        if poll_options_all
        else poll_options_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"poll_options_all": poll_options_all},
    }
    return res


async def get_poll_options_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PollOptions)
    query = query.filter(and_(models.PollOptions.id == id))

    poll_options_one = query.first()

    poll_options_one = (
        (
            poll_options_one.to_dict()
            if hasattr(poll_options_one, "to_dict")
            else vars(poll_options_one)
        )
        if poll_options_one
        else poll_options_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"poll_options_one": poll_options_one},
    }
    return res


async def post_poll_options(
    request: Request,
    db: Session,
    raw_data: schemas.PostPollOptions,
):
    post_id: Union[int, float] = raw_data.post_id
    option_text: str = raw_data.option_text
    vote_count: Union[int, float] = raw_data.vote_count
    position: Union[int, float] = raw_data.position
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "position": position,
        "vote_count": vote_count,
        "option_text": option_text,
        "created_at_dt": created_at_dt,
    }
    new_poll_options = models.PollOptions(**record_to_be_added)
    db.add(new_poll_options)
    db.commit()
    db.refresh(new_poll_options)
    poll_options_inserted_record = new_poll_options.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"poll_options_inserted_record": poll_options_inserted_record},
    }
    return res


async def put_poll_options_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPollOptionsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    option_text: str = raw_data.option_text
    vote_count: Union[int, float] = raw_data.vote_count
    position: Union[int, float] = raw_data.position
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PollOptions)
    query = query.filter(and_(models.PollOptions.id == id))
    poll_options_edited_record = query.first()

    if poll_options_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "position": position,
            "vote_count": vote_count,
            "option_text": option_text,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(poll_options_edited_record, key, value)

        db.commit()

        db.refresh(poll_options_edited_record)

        poll_options_edited_record = (
            poll_options_edited_record.to_dict()
            if hasattr(poll_options_edited_record, "to_dict")
            else vars(poll_options_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"poll_options_edited_record": poll_options_edited_record},
    }
    return res


async def delete_poll_options_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PollOptions)
    query = query.filter(and_(models.PollOptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        poll_options_deleted = record_to_delete.to_dict()
    else:
        poll_options_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"poll_options_deleted": poll_options_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    website_url: str = raw_data.website_url
    follower_count: Union[int, float] = raw_data.follower_count
    following_count: Union[int, float] = raw_data.following_count
    post_count: Union[int, float] = raw_data.post_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "post_count": post_count,
        "website_url": website_url,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "follower_count": follower_count,
        "following_count": following_count,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    website_url: str = raw_data.website_url
    follower_count: Union[int, float] = raw_data.follower_count
    following_count: Union[int, float] = raw_data.following_count
    post_count: Union[int, float] = raw_data.post_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "post_count": post_count,
            "website_url": website_url,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "follower_count": follower_count,
            "following_count": following_count,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_story_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.StoryReactions)

    story_reactions_all = query.all()
    story_reactions_all = (
        [new_data.to_dict() for new_data in story_reactions_all]
        if story_reactions_all
        else story_reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_reactions_all": story_reactions_all},
    }
    return res


async def get_story_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryReactions)
    query = query.filter(and_(models.StoryReactions.id == id))

    story_reactions_one = query.first()

    story_reactions_one = (
        (
            story_reactions_one.to_dict()
            if hasattr(story_reactions_one, "to_dict")
            else vars(story_reactions_one)
        )
        if story_reactions_one
        else story_reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_reactions_one": story_reactions_one},
    }
    return res


async def post_story_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostStoryReactions,
):
    story_id: Union[int, float] = raw_data.story_id
    user_id: Union[int, float] = raw_data.user_id
    reaction_type: str = raw_data.reaction_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "story_id": story_id,
        "created_at_dt": created_at_dt,
        "reaction_type": reaction_type,
    }
    new_story_reactions = models.StoryReactions(**record_to_be_added)
    db.add(new_story_reactions)
    db.commit()
    db.refresh(new_story_reactions)
    story_reactions_inserted_record = new_story_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_reactions_inserted_record": story_reactions_inserted_record},
    }
    return res


async def put_story_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoryReactionsId,
):
    id: str = raw_data.id
    story_id: Union[int, float] = raw_data.story_id
    user_id: Union[int, float] = raw_data.user_id
    reaction_type: str = raw_data.reaction_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StoryReactions)
    query = query.filter(and_(models.StoryReactions.id == id))
    story_reactions_edited_record = query.first()

    if story_reactions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "story_id": story_id,
            "created_at_dt": created_at_dt,
            "reaction_type": reaction_type,
        }.items():
            setattr(story_reactions_edited_record, key, value)

        db.commit()

        db.refresh(story_reactions_edited_record)

        story_reactions_edited_record = (
            story_reactions_edited_record.to_dict()
            if hasattr(story_reactions_edited_record, "to_dict")
            else vars(story_reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_reactions_edited_record": story_reactions_edited_record},
    }
    return res


async def delete_story_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryReactions)
    query = query.filter(and_(models.StoryReactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        story_reactions_deleted = record_to_delete.to_dict()
    else:
        story_reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_reactions_deleted": story_reactions_deleted},
    }
    return res


async def get_story_views_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryViews)
    query = query.filter(and_(models.StoryViews.id == id))

    story_views_one = query.first()

    story_views_one = (
        (
            story_views_one.to_dict()
            if hasattr(story_views_one, "to_dict")
            else vars(story_views_one)
        )
        if story_views_one
        else story_views_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_views_one": story_views_one},
    }
    return res


async def post_story_views(
    request: Request,
    db: Session,
    raw_data: schemas.PostStoryViews,
):
    story_id: Union[int, float] = raw_data.story_id
    viewer_id: Union[int, float] = raw_data.viewer_id
    viewed_at_dt: str = convert_to_datetime(raw_data.viewed_at_dt)

    record_to_be_added = {
        "story_id": story_id,
        "viewer_id": viewer_id,
        "viewed_at_dt": viewed_at_dt,
    }
    new_story_views = models.StoryViews(**record_to_be_added)
    db.add(new_story_views)
    db.commit()
    db.refresh(new_story_views)
    story_views_inserted_record = new_story_views.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_views_inserted_record": story_views_inserted_record},
    }
    return res


async def put_story_views_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoryViewsId,
):
    id: str = raw_data.id
    story_id: Union[int, float] = raw_data.story_id
    viewer_id: Union[int, float] = raw_data.viewer_id
    viewed_at_dt: str = convert_to_datetime(raw_data.viewed_at_dt)

    query = db.query(models.StoryViews)
    query = query.filter(and_(models.StoryViews.id == id))
    story_views_edited_record = query.first()

    if story_views_edited_record:
        for key, value in {
            "id": id,
            "story_id": story_id,
            "viewer_id": viewer_id,
            "viewed_at_dt": viewed_at_dt,
        }.items():
            setattr(story_views_edited_record, key, value)

        db.commit()

        db.refresh(story_views_edited_record)

        story_views_edited_record = (
            story_views_edited_record.to_dict()
            if hasattr(story_views_edited_record, "to_dict")
            else vars(story_views_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_views_edited_record": story_views_edited_record},
    }
    return res


async def delete_story_views_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryViews)
    query = query.filter(and_(models.StoryViews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        story_views_deleted = record_to_delete.to_dict()
    else:
        story_views_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_views_deleted": story_views_deleted},
    }
    return res


async def get_story_highlights_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryHighlights)
    query = query.filter(and_(models.StoryHighlights.id == id))

    story_highlights_one = query.first()

    story_highlights_one = (
        (
            story_highlights_one.to_dict()
            if hasattr(story_highlights_one, "to_dict")
            else vars(story_highlights_one)
        )
        if story_highlights_one
        else story_highlights_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlights_one": story_highlights_one},
    }
    return res


async def post_story_highlights(
    request: Request,
    db: Session,
    raw_data: schemas.PostStoryHighlights,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    cover_url: str = raw_data.cover_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "cover_url": cover_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_story_highlights = models.StoryHighlights(**record_to_be_added)
    db.add(new_story_highlights)
    db.commit()
    db.refresh(new_story_highlights)
    story_highlights_inserted_record = new_story_highlights.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlights_inserted_record": story_highlights_inserted_record},
    }
    return res


async def put_story_highlights_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoryHighlightsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    cover_url: str = raw_data.cover_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.StoryHighlights)
    query = query.filter(and_(models.StoryHighlights.id == id))
    story_highlights_edited_record = query.first()

    if story_highlights_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "cover_url": cover_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(story_highlights_edited_record, key, value)

        db.commit()

        db.refresh(story_highlights_edited_record)

        story_highlights_edited_record = (
            story_highlights_edited_record.to_dict()
            if hasattr(story_highlights_edited_record, "to_dict")
            else vars(story_highlights_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlights_edited_record": story_highlights_edited_record},
    }
    return res


async def delete_story_highlights_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryHighlights)
    query = query.filter(and_(models.StoryHighlights.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        story_highlights_deleted = record_to_delete.to_dict()
    else:
        story_highlights_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlights_deleted": story_highlights_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_user_interests(
    request: Request,
    db: Session,
):

    query = db.query(models.UserInterests)

    user_interests_all = query.all()
    user_interests_all = (
        [new_data.to_dict() for new_data in user_interests_all]
        if user_interests_all
        else user_interests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_interests_all": user_interests_all},
    }
    return res


async def get_user_interests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserInterests)
    query = query.filter(and_(models.UserInterests.id == id))

    user_interests_one = query.first()

    user_interests_one = (
        (
            user_interests_one.to_dict()
            if hasattr(user_interests_one, "to_dict")
            else vars(user_interests_one)
        )
        if user_interests_one
        else user_interests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_interests_one": user_interests_one},
    }
    return res


async def post_user_interests(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserInterests,
):
    user_id: Union[int, float] = raw_data.user_id
    interest_id: Union[int, float] = raw_data.interest_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "interest_id": interest_id,
        "created_at_dt": created_at_dt,
    }
    new_user_interests = models.UserInterests(**record_to_be_added)
    db.add(new_user_interests)
    db.commit()
    db.refresh(new_user_interests)
    user_interests_inserted_record = new_user_interests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_interests_inserted_record": user_interests_inserted_record},
    }
    return res


async def put_user_interests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserInterestsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    interest_id: Union[int, float] = raw_data.interest_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserInterests)
    query = query.filter(and_(models.UserInterests.id == id))
    user_interests_edited_record = query.first()

    if user_interests_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "interest_id": interest_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_interests_edited_record, key, value)

        db.commit()

        db.refresh(user_interests_edited_record)

        user_interests_edited_record = (
            user_interests_edited_record.to_dict()
            if hasattr(user_interests_edited_record, "to_dict")
            else vars(user_interests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_interests_edited_record": user_interests_edited_record},
    }
    return res


async def delete_user_interests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserInterests)
    query = query.filter(and_(models.UserInterests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_interests_deleted = record_to_delete.to_dict()
    else:
        user_interests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_interests_deleted": user_interests_deleted},
    }
    return res

"""Posts API — create and list posts for the authenticated user."""

import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.auth.routes import get_current_user
from app.db import repository
from app.db.database import get_session
from app.db.models import User

router = APIRouter(prefix="/posts", tags=["posts"])


class PostCreate(BaseModel):
    title: str
    body: str


class PostOut(BaseModel):
    id: str
    title: str
    body: str
    created_at: datetime.datetime


@router.get("", response_model=list[PostOut])
def list_posts(
    limit: int = 20,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
):
    with get_session() as session:
        posts = repository.list_posts(session, current_user.id, limit=limit, offset=offset)
        return [
            PostOut(id=p.id, title=p.title, body=p.body, created_at=p.created_at)
            for p in posts
        ]


@router.post("", response_model=PostOut, status_code=201)
def create_post(data: PostCreate, current_user: User = Depends(get_current_user)):
    with get_session() as session:
        post = repository.create_post(session, current_user.id, data.title, data.body)
        return PostOut(id=post.id, title=post.title, body=post.body, created_at=post.created_at)

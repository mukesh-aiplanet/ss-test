"""Data-access helpers (repository pattern) for users and posts."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Post, User


def get_user_by_email(session: Session, email: str) -> User | None:
    return session.scalar(select(User).where(User.email == email))


def get_user_by_id(session: Session, user_id: str) -> User | None:
    return session.get(User, user_id)


def create_user(session: Session, email: str, hashed_password: str, full_name: str | None = None) -> User:
    user = User(email=email, hashed_password=hashed_password, full_name=full_name)
    session.add(user)
    session.flush()
    return user


def list_posts(session: Session, author_id: str, limit: int = 20, offset: int = 0) -> list[Post]:
    stmt = (
        select(Post)
        .where(Post.author_id == author_id)
        .order_by(Post.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(session.scalars(stmt).all())


def create_post(session: Session, author_id: str, title: str, body: str) -> Post:
    post = Post(author_id=author_id, title=title, body=body)
    session.add(post)
    session.flush()
    return post

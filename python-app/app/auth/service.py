"""Authentication use-cases: register and login."""

from sqlalchemy.orm import Session

from app.auth.security import create_access_token, hash_password, verify_password
from app.db import repository
from app.db.models import User


class AuthError(Exception):
    """Raised when authentication fails."""


def register_user(session: Session, email: str, password: str, full_name: str | None = None) -> User:
    if repository.get_user_by_email(session, email):
        raise AuthError("A user with this email already exists")
    return repository.create_user(
        session,
        email=email,
        hashed_password=hash_password(password),
        full_name=full_name,
    )


def authenticate(session: Session, email: str, password: str) -> User:
    user = repository.get_user_by_email(session, email)
    if not user or not verify_password(password, user.hashed_password):
        raise AuthError("Invalid email or password")
    if not user.is_active:
        raise AuthError("User account is disabled")
    return user


def login(session: Session, email: str, password: str) -> str:
    """Authenticate and return a signed access token."""
    user = authenticate(session, email, password)
    return create_access_token(subject=user.id)

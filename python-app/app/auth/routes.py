"""FastAPI auth routes: register, login, and the current-user dependency."""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr

from app.auth import service
from app.auth.security import decode_access_token
from app.db import repository
from app.db.database import get_session
from app.db.models import User
from app.tasks.jobs import send_welcome_email

router = APIRouter(prefix="/auth", tags=["auth"])
_bearer = HTTPBearer()


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/register", response_model=TokenResponse)
def register(data: RegisterRequest):
    with get_session() as session:
        try:
            user = service.register_user(session, data.email, data.password, data.full_name)
        except service.AuthError as exc:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
        # Send the welcome email in the background.
        send_welcome_email.delay(user.email, user.full_name or "there")
        token = service.login(session, data.email, data.password)
    return TokenResponse(access_token=token)


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest):
    with get_session() as session:
        try:
            token = service.login(session, data.email, data.password)
        except service.AuthError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))
    return TokenResponse(access_token=token)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
) -> User:
    user_id = decode_access_token(credentials.credentials)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    with get_session() as session:
        user = repository.get_user_by_id(session, user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
        return user

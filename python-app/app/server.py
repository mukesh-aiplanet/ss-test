"""FastAPI application entrypoint — wires auth and posts, and initializes the DB."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.auth.routes import router as auth_router
from app.config import settings
from app.db.database import init_db
from app.posts.routes import router as posts_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)
    app.include_router(auth_router)
    app.include_router(posts_router)
    app.include_router(main_router)
    app.include_router(app_router)


    @app.get("/health", tags=["system"])
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()

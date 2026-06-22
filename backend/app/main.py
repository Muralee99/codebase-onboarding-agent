"""FastAPI application factory for the Codebase Onboarding Agent."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import close_mongo_connection, connect_to_mongo
from .routes import chat, health, onboarding, settings as settings_routes


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()
    yield
    await close_mongo_connection()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Codebase Onboarding Agent",
        description="Orbit-grounded onboarding for unfamiliar GitLab repositories.",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    api = "/api"
    app.include_router(health.router, prefix=api)
    app.include_router(settings_routes.router, prefix=api)
    app.include_router(onboarding.router, prefix=api)
    app.include_router(chat.router, prefix=api)

    @app.get("/")
    async def root() -> dict:
        return {"service": "codebase-onboarding-agent", "docs": "/docs", "api": api}

    return app


app = create_app()

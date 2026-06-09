# module1_api/main.py
"""Application factory for the Virtual Library FastAPI service."""

import os
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from module1_api.database import create_tables
from module1_api.routes import router

load_dotenv()

API_HOST: str = os.getenv("API_HOST", "127.0.0.1")
API_PORT: int = int(os.getenv("API_PORT", "8000"))
API_RELOAD: bool = os.getenv("API_RELOAD", "true").lower() == "true"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Run startup and shutdown tasks using the modern lifespan API."""
    await create_tables()
    yield


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    app = FastAPI(
        title="Virtual Library API",
        description=(
            "A RESTful API for managing a virtual book library. "
            "Built with FastAPI, SQLAlchemy (async), and SQLite."
        ),
        version="1.0.0",
        contact={"name": "Rubens Santos", "email": "rubens8965@gmail.com"},
        license_info={"name": "MIT"},
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(router)

    @app.get("/", tags=["health"])
    async def health_check() -> dict[str, str]:
        """Return API health status."""
        return {"status": "ok", "service": "Virtual Library API"}

    return app


app = create_app()

if __name__ == "__main__":
    uvicorn.run("module1_api.main:app", host=API_HOST, port=API_PORT, reload=API_RELOAD)

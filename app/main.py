from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.admin_panel import admin_panel_router
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import Base, engine, ensure_schema_updates
from app.core.exceptions import register_exception_handlers
from app.core.seed import seed_initial_admin


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Create tables, apply additive updates, and seed initial admin on startup."""
    Base.metadata.create_all(bind=engine)
    ensure_schema_updates(engine)
    with Session(engine) as db:
        seed_initial_admin(db)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

register_exception_handlers(app)
Path("uploads/products").mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.include_router(admin_panel_router)
app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, bool | int | str]:
    """Basic health check endpoint."""
    return {
        "success": True,
        "status_code": 200,
        "status": "ok",
        "message": "Service is healthy.",
    }

from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app import models  # noqa: F401 - imports model metadata
from app.api.v1.router import api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Development convenience only. Use Alembic migrations in the next increment.
    if settings.app_env == "development":
        Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title=settings.app_name, version="0.2.0", lifespan=lifespan)
app.include_router(api_router, prefix="/api/v1")

@app.get("/health", tags=["health"])
def health():
    return {"status": "ok", "app": settings.app_name, "version": "0.2.0"}

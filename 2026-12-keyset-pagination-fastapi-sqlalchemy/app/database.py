import os

from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine

from app.models import Base

DEFAULT_URL = "postgresql+asyncpg://app:app@db:5432/app"


def make_engine(url: str | None = None) -> AsyncEngine:
    return create_async_engine(url or os.environ.get("DATABASE_URL", DEFAULT_URL))


def make_session_factory(engine: AsyncEngine) -> async_sessionmaker:
    return async_sessionmaker(engine, expire_on_commit=False)


async def create_schema(engine: AsyncEngine) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

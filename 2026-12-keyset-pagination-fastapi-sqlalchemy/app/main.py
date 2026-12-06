from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import create_schema, make_engine, make_session_factory
from app.pagination import InvalidCursorError, list_events


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: str
    title: str


class EventPage(BaseModel):
    items: list[EventOut]
    next_cursor: str | None


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = getattr(app.state, "engine", None) or make_engine()
    app.state.engine = engine
    app.state.session_factory = make_session_factory(engine)
    await create_schema(engine)
    yield
    await engine.dispose()


app = FastAPI(title="Keyset pagination", lifespan=lifespan)


async def get_session(request: Request):
    async with request.app.state.session_factory() as session:
        yield session


@app.get("/events", response_model=EventPage)
async def get_events(
    limit: int = Query(20, ge=1, le=100),
    cursor: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    try:
        page = await list_events(session, limit, cursor)
    except InvalidCursorError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return EventPage(
        items=[
            EventOut(id=e.id, created_at=e.created_at.isoformat(), title=e.title)
            for e in page.items
        ],
        next_cursor=page.next_cursor,
    )

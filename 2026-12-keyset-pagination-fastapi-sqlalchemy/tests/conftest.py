from datetime import datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine

from app.database import make_session_factory
from app.main import app
from app.models import Event


@pytest.fixture
async def client(tmp_path):
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'test.db'}")
    app.state.engine = engine

    async with app.router.lifespan_context(app):
        factory = make_session_factory(engine)
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        async with factory() as session:
            # 25 events, three per second, so timestamps collide on purpose.
            session.add_all(
                Event(created_at=start + timedelta(seconds=i // 3), title=f"Event {i}")
                for i in range(25)
            )
            await session.commit()

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            yield c

    del app.state.engine

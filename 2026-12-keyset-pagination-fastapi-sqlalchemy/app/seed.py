import asyncio
import os
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select

from app.database import create_schema, make_engine, make_session_factory
from app.models import Event

TOTAL = int(os.environ.get("SEED_ROWS", "200000"))


async def main() -> None:
    engine = make_engine()
    await create_schema(engine)
    session_factory = make_session_factory(engine)

    async with session_factory() as session:
        if await session.scalar(select(func.count()).select_from(Event)):
            print("already seeded")
            return

        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        # Several events share the same second on purpose: the id breaks ties.
        rows = [
            {"created_at": start + timedelta(seconds=i // 3), "title": f"Event {i}"}
            for i in range(TOTAL)
        ]
        for offset in range(0, TOTAL, 10_000):
            await session.execute(Event.__table__.insert(), rows[offset:offset + 10_000])
        await session.commit()
        print(f"seeded {TOTAL} events")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())

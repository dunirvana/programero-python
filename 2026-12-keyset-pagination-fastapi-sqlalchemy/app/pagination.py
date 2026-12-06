import base64
import json
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Event


class InvalidCursorError(ValueError):
    pass


@dataclass
class Page:
    items: list[Event]
    next_cursor: str | None


def encode_cursor(event: Event) -> str:
    payload = {"created_at": event.created_at.isoformat(), "id": event.id}
    return base64.urlsafe_b64encode(json.dumps(payload).encode()).decode()


def decode_cursor(cursor: str) -> tuple[datetime, int]:
    try:
        payload = json.loads(base64.urlsafe_b64decode(cursor.encode()))
        return datetime.fromisoformat(payload["created_at"]), int(payload["id"])
    except (ValueError, KeyError, TypeError) as exc:
        raise InvalidCursorError("malformed cursor") from exc


async def list_events(session: AsyncSession, limit: int, cursor: str | None = None) -> Page:
    query = select(Event).order_by(Event.created_at.desc(), Event.id.desc())

    if cursor is not None:
        created_at, last_id = decode_cursor(cursor)
        query = query.where(tuple_(Event.created_at, Event.id) < tuple_(created_at, last_id))

    # Fetch one extra row to know whether another page exists.
    rows = list((await session.scalars(query.limit(limit + 1))).all())
    has_more = len(rows) > limit
    items = rows[:limit]

    return Page(items=items, next_cursor=encode_cursor(items[-1]) if has_more else None)

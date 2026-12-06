import base64
from datetime import datetime, timezone

from httpx import AsyncClient

from app.database import make_session_factory
from app.main import app
from app.models import Event


async def fetch_all(client: AsyncClient, limit: int) -> list[dict]:
    items: list[dict] = []
    cursor = None
    while True:
        params = {"limit": limit}
        if cursor:
            params["cursor"] = cursor
        body = (await client.get("/events", params=params)).json()
        items.extend(body["items"])
        cursor = body["next_cursor"]
        if cursor is None:
            return items


async def test_first_page_has_limit_items_and_cursor(client: AsyncClient):
    body = (await client.get("/events", params={"limit": 10})).json()

    assert len(body["items"]) == 10
    assert body["next_cursor"] is not None


async def test_walking_pages_returns_every_event_exactly_once(client: AsyncClient):
    items = await fetch_all(client, limit=7)

    ids = [item["id"] for item in items]
    assert len(ids) == 25
    assert len(set(ids)) == 25


async def test_order_is_newest_first_with_id_as_tiebreaker(client: AsyncClient):
    items = await fetch_all(client, limit=4)

    keys = [(item["created_at"], item["id"]) for item in items]
    assert keys == sorted(keys, reverse=True)


async def test_last_page_has_no_cursor(client: AsyncClient):
    body = (await client.get("/events", params={"limit": 100})).json()

    assert len(body["items"]) == 25
    assert body["next_cursor"] is None


async def test_exact_multiple_of_limit_does_not_return_empty_extra_page(client: AsyncClient):
    items = await fetch_all(client, limit=5)

    assert len(items) == 25


async def test_malformed_cursor_returns_400(client: AsyncClient):
    response = await client.get("/events", params={"cursor": "not-a-cursor"})

    assert response.status_code == 400


async def test_cursor_with_valid_base64_but_wrong_shape_returns_400(client: AsyncClient):
    cursor = base64.urlsafe_b64encode(b'{"foo": 1}').decode()

    response = await client.get("/events", params={"cursor": cursor})

    assert response.status_code == 400


async def test_limit_above_maximum_is_rejected(client: AsyncClient):
    response = await client.get("/events", params={"limit": 1000})

    assert response.status_code == 422


async def test_new_event_inserted_during_pagination_does_not_shift_pages(client: AsyncClient):
    first = (await client.get("/events", params={"limit": 5})).json()

    async with make_session_factory(app.state.engine)() as session:
        session.add(Event(created_at=datetime(2030, 1, 1, tzinfo=timezone.utc), title="Newest"))
        await session.commit()

    second = (await client.get("/events", params={"limit": 5, "cursor": first["next_cursor"]})).json()

    first_ids = {item["id"] for item in first["items"]}
    assert first_ids.isdisjoint(item["id"] for item in second["items"])

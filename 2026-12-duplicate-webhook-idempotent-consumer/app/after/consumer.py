import sqlite3
from collections.abc import Callable
from enum import StrEnum

from app.events import PaymentConfirmed

type EventHandler = Callable[[sqlite3.Connection, PaymentConfirmed], None]


class ConsumeResult(StrEnum):
    PROCESSED = "processed"
    DUPLICATE = "duplicate"


class IdempotentConsumer:
    def __init__(self, conn: sqlite3.Connection, handler: EventHandler) -> None:
        self._conn = conn
        self._handler = handler

    def consume(self, event: PaymentConfirmed) -> ConsumeResult:
        try:
            with self._conn:  # marker and side effect share one transaction
                self._conn.execute(
                    "INSERT INTO processed_events (event_id) VALUES (?)",
                    (event.event_id,),
                )
                self._handler(self._conn, event)
        except sqlite3.IntegrityError as error:
            if not _is_duplicate_event(error):
                raise
            return ConsumeResult.DUPLICATE
        return ConsumeResult.PROCESSED


def _is_duplicate_event(error: sqlite3.IntegrityError) -> bool:
    return "processed_events.event_id" in str(error)

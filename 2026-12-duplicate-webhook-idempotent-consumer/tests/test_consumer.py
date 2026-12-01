import sqlite3

import pytest

from app.after.consumer import ConsumeResult, IdempotentConsumer
from app.after.payments import credit_account
from app.database import get_balance, open_account
from app.events import PaymentConfirmed, UnknownAccountError


def make_event(event_id: str = "evt-1", account_id: str = "acc-1") -> PaymentConfirmed:
    return PaymentConfirmed(event_id=event_id, account_id=account_id, amount_cents=5_000)


def test_first_delivery_is_processed(conn):
    consumer = IdempotentConsumer(conn, credit_account)

    assert consumer.consume(make_event()) is ConsumeResult.PROCESSED
    assert get_balance(conn, "acc-1") == 5_000


def test_redelivered_event_is_ignored(conn):
    consumer = IdempotentConsumer(conn, credit_account)
    event = make_event()

    consumer.consume(event)
    result = consumer.consume(event)

    assert result is ConsumeResult.DUPLICATE
    assert get_balance(conn, "acc-1") == 5_000


def test_different_events_are_all_processed(conn):
    consumer = IdempotentConsumer(conn, credit_account)

    consumer.consume(make_event("evt-1"))
    consumer.consume(make_event("evt-2"))

    assert get_balance(conn, "acc-1") == 10_000


def test_failed_handler_does_not_mark_event_as_processed(conn):
    consumer = IdempotentConsumer(conn, credit_account)
    event = make_event(account_id="acc-2")

    with pytest.raises(UnknownAccountError):
        consumer.consume(event)

    open_account(conn, "acc-2")
    assert consumer.consume(event) is ConsumeResult.PROCESSED
    assert get_balance(conn, "acc-2") == 5_000


def test_unrelated_integrity_errors_are_not_swallowed(conn):
    def broken_handler(connection, event):
        connection.execute("INSERT INTO accounts (id) VALUES (?)", ("acc-1",))

    consumer = IdempotentConsumer(conn, broken_handler)

    with pytest.raises(sqlite3.IntegrityError, match="accounts.id"):
        consumer.consume(make_event())

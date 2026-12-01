from app.before.handler import handle_payment_confirmed
from app.database import get_balance
from app.events import PaymentConfirmed


def test_redelivered_event_credits_the_account_twice(conn):
    event = PaymentConfirmed(event_id="evt-1", account_id="acc-1", amount_cents=5_000)

    handle_payment_confirmed(conn, event)
    handle_payment_confirmed(conn, event)  # provider retry after a timeout

    assert get_balance(conn, "acc-1") == 10_000

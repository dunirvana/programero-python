import sqlite3

from app.events import PaymentConfirmed, UnknownAccountError


def handle_payment_confirmed(conn: sqlite3.Connection, event: PaymentConfirmed) -> None:
    # Every delivery credits the account. The provider retries on timeout,
    # so the same event arriving twice means the customer gets paid twice.
    with conn:
        cursor = conn.execute(
            "UPDATE accounts SET balance_cents = balance_cents + ? WHERE id = ?",
            (event.amount_cents, event.account_id),
        )
        if cursor.rowcount == 0:
            raise UnknownAccountError(event.account_id)

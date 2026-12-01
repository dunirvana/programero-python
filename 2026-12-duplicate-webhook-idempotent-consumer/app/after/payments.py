import sqlite3

from app.events import PaymentConfirmed, UnknownAccountError


def credit_account(conn: sqlite3.Connection, event: PaymentConfirmed) -> None:
    cursor = conn.execute(
        "UPDATE accounts SET balance_cents = balance_cents + ? WHERE id = ?",
        (event.amount_cents, event.account_id),
    )
    if cursor.rowcount == 0:
        raise UnknownAccountError(event.account_id)

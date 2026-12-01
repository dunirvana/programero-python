import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    id TEXT PRIMARY KEY,
    balance_cents INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS processed_events (
    event_id TEXT PRIMARY KEY,
    processed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path, autocommit=False)
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def open_account(conn: sqlite3.Connection, account_id: str) -> None:
    with conn:
        conn.execute("INSERT OR IGNORE INTO accounts (id) VALUES (?)", (account_id,))


def get_balance(conn: sqlite3.Connection, account_id: str) -> int | None:
    row = conn.execute(
        "SELECT balance_cents FROM accounts WHERE id = ?", (account_id,)
    ).fetchone()
    return row[0] if row else None

import sqlite3
from collections.abc import Iterator

import pytest

from app.database import connect, open_account


@pytest.fixture
def conn(tmp_path) -> Iterator[sqlite3.Connection]:
    connection = connect(str(tmp_path / "payments.db"))
    open_account(connection, "acc-1")
    yield connection
    connection.close()

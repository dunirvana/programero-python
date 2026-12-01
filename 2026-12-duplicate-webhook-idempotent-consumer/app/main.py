import os
import sqlite3
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.after.consumer import IdempotentConsumer
from app.after.payments import credit_account
from app.database import connect, get_balance, open_account
from app.events import PaymentConfirmed, UnknownAccountError


class PaymentWebhook(BaseModel):
    event_id: str = Field(min_length=1)
    account_id: str = Field(min_length=1)
    amount_cents: int = Field(gt=0)


def get_connection() -> Iterator[sqlite3.Connection]:
    conn = connect(os.getenv("DATABASE_PATH", "payments.db"))
    try:
        yield conn
    finally:
        conn.close()


Connection = Annotated[sqlite3.Connection, Depends(get_connection)]

app = FastAPI(title="Payment webhooks")


@app.post("/webhooks/payments")
def receive_payment(payload: PaymentWebhook, conn: Connection) -> dict[str, str]:
    event = PaymentConfirmed(**payload.model_dump())
    consumer = IdempotentConsumer(conn, credit_account)
    try:
        result = consumer.consume(event)
    except UnknownAccountError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {"status": result}


@app.put("/accounts/{account_id}", status_code=204)
def create_account(account_id: str, conn: Connection) -> None:
    open_account(conn, account_id)


@app.get("/accounts/{account_id}")
def read_account(account_id: str, conn: Connection) -> dict[str, str | int]:
    balance = get_balance(conn, account_id)
    if balance is None:
        raise HTTPException(status_code=404, detail="account not found")
    return {"account_id": account_id, "balance_cents": balance}

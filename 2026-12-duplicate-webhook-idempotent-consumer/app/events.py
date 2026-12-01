from dataclasses import dataclass


@dataclass(frozen=True)
class PaymentConfirmed:
    event_id: str
    account_id: str
    amount_cents: int


class UnknownAccountError(Exception):
    def __init__(self, account_id: str) -> None:
        super().__init__(f"account {account_id!r} not found")
        self.account_id = account_id

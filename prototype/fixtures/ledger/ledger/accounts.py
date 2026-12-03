"""Accounts and balances."""


class Account:
    def __init__(self, account_id: str, owner: str, currency: str = "INR"):
        if not account_id:
            raise ValueError("account_id required")
        self.id = account_id
        self.owner = owner
        self.currency = currency
        self.balance_cents = 0
        self.frozen = False

    def freeze(self) -> None:
        self.frozen = True

    def unfreeze(self) -> None:
        self.frozen = False


class AccountBook:
    def __init__(self):
        self._accounts = {}

    def open(self, account: Account) -> None:
        if account.id in self._accounts:
            raise ValueError(f"account exists: {account.id}")
        self._accounts[account.id] = account

    def get(self, account_id: str) -> Account:
        try:
            return self._accounts[account_id]
        except KeyError:
            raise KeyError(f"unknown account: {account_id}")

    def all(self) -> list:
        return list(self._accounts.values())

    def total_balance_cents(self) -> int:
        return sum(a.balance_cents for a in self._accounts.values())

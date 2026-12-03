"""Deposits, withdrawals and transfers with a journal."""
import itertools

from .accounts import AccountBook

_ids = itertools.count(1)


class Journal:
    def __init__(self):
        self.entries = []

    def record(self, kind: str, account_id: str, amount_cents: int, note: str = "") -> dict:
        e = {"id": next(_ids), "kind": kind, "account": account_id,
             "amount_cents": amount_cents, "note": note}
        self.entries.append(e)
        return e


class Teller:
    def __init__(self, book: AccountBook, journal: Journal):
        self.book = book
        self.journal = journal

    def deposit(self, account_id: str, amount_cents: int, note: str = "") -> dict:
        if amount_cents <= 0:
            raise ValueError("amount must be positive")
        acct = self.book.get(account_id)
        if acct.frozen:
            raise ValueError("account frozen")
        acct.balance_cents += amount_cents
        return self.journal.record("deposit", account_id, amount_cents, note)

    def withdraw(self, account_id: str, amount_cents: int, note: str = "") -> dict:
        if amount_cents <= 0:
            raise ValueError("amount must be positive")
        acct = self.book.get(account_id)
        if acct.frozen:
            raise ValueError("account frozen")
        if acct.balance_cents < amount_cents:
            raise ValueError("insufficient funds")
        acct.balance_cents -= amount_cents
        return self.journal.record("withdrawal", account_id, amount_cents, note)

    def transfer(self, src_id: str, dst_id: str, amount_cents: int, note: str = "") -> None:
        src = self.book.get(src_id)
        dst = self.book.get(dst_id)
        if src.currency != dst.currency:
            raise ValueError("currency mismatch")
        self.withdraw(src_id, amount_cents, note or f"transfer to {dst_id}")
        self.deposit(dst_id, amount_cents, note or f"transfer from {src_id}")

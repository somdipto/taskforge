from ledger.accounts import Account, AccountBook
from ledger.transactions import Journal, Teller
from ledger.interest import accrue_cents


def setup_teller():
    book = AccountBook()
    book.open(Account("A", "Asha"))
    book.open(Account("B", "Biju"))
    return Teller(book, Journal())


def test_deposit_withdraw():
    t = setup_teller()
    t.deposit("A", 10000)
    t.withdraw("A", 2500)
    assert t.book.get("A").balance_cents == 7500


def test_transfer():
    t = setup_teller()
    t.deposit("A", 5000)
    t.transfer("A", "B", 2000)
    assert t.book.get("B").balance_cents == 2000


def test_interest():
    assert accrue_cents(100000, 0.05, 365) == 5000

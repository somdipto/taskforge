"""Order lifecycle."""
import itertools

from .cart import Cart

_ids = itertools.count(1000)

STATUSES = ("placed", "paid", "shipped", "delivered", "cancelled")

_ALLOWED = {
    "placed": {"paid", "cancelled"},
    "paid": {"shipped", "cancelled"},
    "shipped": {"delivered"},
    "delivered": set(),
    "cancelled": set(),
}


class Order:
    def __init__(self, cart: Cart):
        if len(cart) == 0:
            raise ValueError("cannot order an empty cart")
        self.id = next(_ids)
        self.lines = cart.items()
        self.total_cents = cart.subtotal_cents()
        self.status = "placed"

    def transition(self, new_status: str) -> None:
        if new_status not in STATUSES:
            raise ValueError(f"unknown status: {new_status}")
        if new_status not in _ALLOWED[self.status]:
            raise ValueError(f"cannot move {self.status} -> {new_status}")
        self.status = new_status

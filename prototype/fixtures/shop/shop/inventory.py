"""Stock tracking with reservations."""


class Inventory:
    def __init__(self):
        self._stock = {}        # sku -> on-hand units
        self._reserved = {}     # sku -> reserved units

    def set_stock(self, sku: str, units: int) -> None:
        if units < 0:
            raise ValueError("stock cannot be negative")
        self._stock[sku] = units
        self._reserved.setdefault(sku, 0)
        if self._reserved[sku] > units:
            raise ValueError("stock below existing reservations")

    def available(self, sku: str) -> int:
        return self._stock.get(sku, 0) - self._reserved.get(sku, 0)

    def reserve(self, sku: str, qty: int) -> None:
        if qty <= 0:
            raise ValueError("qty must be positive")
        if self.available(sku) < qty:
            raise ValueError(f"insufficient stock for {sku}")
        self._reserved[sku] = self._reserved.get(sku, 0) + qty

    def release(self, sku: str, qty: int) -> None:
        if qty <= 0:
            raise ValueError("qty must be positive")
        cur = self._reserved.get(sku, 0)
        if cur < qty:
            raise ValueError("cannot release more than reserved")
        self._reserved[sku] = cur - qty

    def commit(self, sku: str, qty: int) -> None:
        """Convert a reservation into a sale: stock and reservation both drop."""
        self.release(sku, qty)
        self._stock[sku] -= qty

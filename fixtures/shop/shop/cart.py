"""Shopping cart: line items and totals."""
from .catalog import Catalog


class Cart:
    def __init__(self, catalog: Catalog):
        self.catalog = catalog
        self._lines = {}  # sku -> qty

    def add(self, sku: str, qty: int = 1) -> None:
        if qty <= 0:
            raise ValueError("qty must be positive")
        self.catalog.get(sku)
        self._lines[sku] = self._lines.get(sku, 0) + qty

    def remove(self, sku: str) -> None:
        if sku not in self._lines:
            raise KeyError(f"sku not in cart: {sku}")
        del self._lines[sku]

    def set_qty(self, sku: str, qty: int) -> None:
        if qty < 0:
            raise ValueError("qty must be >= 0")
        if sku not in self._lines:
            raise KeyError(f"sku not in cart: {sku}")
        if qty == 0:
            del self._lines[sku]
        else:
            self._lines[sku] = qty

    def qty(self, sku: str) -> int:
        return self._lines.get(sku, 0)

    def items(self) -> list:
        out = []
        for sku, qty in self._lines.items():
            p = self.catalog.get(sku)
            out.append({"sku": sku, "name": p.name, "qty": qty,
                        "unit_price_cents": p.price_cents,
                        "line_total_cents": p.price_cents * qty})
        return out

    def subtotal_cents(self) -> int:
        return sum(i["line_total_cents"] for i in self.items())

    def clear(self) -> None:
        self._lines.clear()

    def __len__(self):
        return sum(self._lines.values())

"""Product catalog: items, search and filtering."""
from dataclasses import dataclass, field


@dataclass
class Product:
    sku: str
    name: str
    price_cents: int
    category: str
    tags: list = field(default_factory=list)
    active: bool = True


class Catalog:
    def __init__(self):
        self._products = {}

    def add(self, product: Product) -> None:
        if product.sku in self._products:
            raise ValueError(f"duplicate sku: {product.sku}")
        self._products[product.sku] = product

    def get(self, sku: str) -> Product:
        try:
            return self._products[sku]
        except KeyError:
            raise KeyError(f"unknown sku: {sku}")

    def remove(self, sku: str) -> None:
        self.get(sku)
        del self._products[sku]

    def search(self, query: str) -> list:
        q = query.lower().strip()
        if not q:
            return []
        return [p for p in self._products.values()
                if p.active and (q in p.name.lower() or q in p.category.lower()
                                 or any(q in t.lower() for t in p.tags))]

    def by_category(self, category: str) -> list:
        return [p for p in self._products.values()
                if p.active and p.category == category]

    def all(self) -> list:
        return list(self._products.values())

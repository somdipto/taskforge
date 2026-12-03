from shop.catalog import Catalog, Product
from shop.cart import Cart
from shop.pricing import tax_cents, format_cents


def make_catalog():
    c = Catalog()
    c.add(Product(sku="A1", name="Apple", price_cents=5000, category="fruit"))
    c.add(Product(sku="B2", name="Bread", price_cents=3000, category="bakery"))
    return c


def test_cart_subtotal():
    cart = Cart(make_catalog())
    cart.add("A1", 2)
    cart.add("B2", 1)
    assert cart.subtotal_cents() == 13000


def test_search():
    c = make_catalog()
    assert [p.sku for p in c.search("apple")] == ["A1"]


def test_tax():
    assert tax_cents(10000) == 1800
    assert format_cents(12345) == "Rs 123.45"

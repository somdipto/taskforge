"""Pricing rules: tax and totals."""

TAX_RATES = {
    "standard": 0.18,
    "reduced": 0.05,
    "zero": 0.0,
}


def tax_cents(amount_cents: int, rate_name: str = "standard") -> int:
    if rate_name not in TAX_RATES:
        raise ValueError(f"unknown tax rate: {rate_name}")
    return round(amount_cents * TAX_RATES[rate_name])


def total_with_tax_cents(amount_cents: int, rate_name: str = "standard") -> int:
    return amount_cents + tax_cents(amount_cents, rate_name)


def format_cents(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}Rs {cents // 100}.{cents % 100:02d}"

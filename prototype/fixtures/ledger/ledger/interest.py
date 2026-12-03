"""Simple interest accrual."""


def accrue_cents(balance_cents: int, annual_rate: float, days: int) -> int:
    """Interest for a period, ACT/365, rounded to nearest cent."""
    if days < 0:
        raise ValueError("days must be >= 0")
    if balance_cents < 0:
        return 0
    return round(balance_cents * annual_rate * days / 365)


def monthly_rate(annual_rate: float) -> float:
    return annual_rate / 12

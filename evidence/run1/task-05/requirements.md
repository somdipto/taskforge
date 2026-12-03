# Item-Level Tax Calculations and Category-Based Tax Rates

Currently, taxes are calculated globally using a single flat rate on the entire amount. Product managers require tax calculations to be determined per item based on product categories (e.g., standard vs. zero-rated goods) to ensure regulatory compliance.

## Requirements
- Extend product or catalog metadata to associate products with specific tax rate names defined in pricing.py.
- Update Cart calculation methods to compute item-level taxes individually and aggregate them into a total tax sum.
- Update Order initialization to correctly capture and store the itemized tax total alongside the subtotal and grand total.

## Acceptance criteria
- A cart containing products with different tax categories (e.g., standard 18% and zero 0%) calculates the correct combined tax amount.
- Cart items and Order lines expose detailed price, tax, and total information.
- Attempting to calculate tax for an unknown category raises an appropriate ValueError.

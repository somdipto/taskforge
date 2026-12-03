# Implement Tiered Shipping Cost Calculation for Carts and Orders

Introduce shipping cost rules that apply a standard flat shipping fee to carts unless the subtotal exceeds a specified threshold qualifying for free shipping, and incorporate shipping into cart and order totals.

## Requirements
- Add a shipping cost calculation function in shop/pricing.py that determines shipping fees based on a subtotal in cents, a flat rate, and a free shipping threshold.
- Update the Cart class in shop/cart.py to include a shipping cost method and a grand total method that adds shipping to the items subtotal.
- Update the Order class in shop/orders.py to incorporate shipping costs into the final order total_cents.

## Acceptance criteria
- Shipping calculation returns the correct flat rate for subtotal amounts below the threshold and zero for amounts meeting or exceeding the threshold.
- Cart instances can compute their shipping cost and final total correctly.
- Order instances correctly capture the shipping cost and include it in their total amount.

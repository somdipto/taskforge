# Implement Coupon Discounts for Carts and Orders

Enhance the shopping cart to support promotional coupon codes. Customers should be able to apply a single coupon to their cart that provides either a percentage-based discount or a fixed-amount discount off the subtotal. This discount must be captured and persisted when the order is placed.

## Requirements
- Modify shop/cart.py to store an optional coupon (code, type, value).
- Support two types of discounts: 'percentage' (e.g., 10% off) and 'fixed' (e.g., Rs 5.00 off).
- Add a method Cart.apply_coupon(code, discount_type, value) to the Cart class.
- Implement Cart.discount_total_cents() to calculate the reduction based on the current subtotal.
- Update shop/orders.py to include discount_cents and ensure Order.total_cents reflects the price after the discount is applied.
- Ensure the total price after discount never drops below zero.

## Acceptance criteria
- Applying a 10% percentage coupon to a Rs 100.00 cart results in a Rs 10.00 discount.
- Applying a Rs 20.00 fixed coupon to a Rs 15.00 cart results in a Rs 15.00 discount (total 0), not a negative value.
- Percentage discounts are rounded to the nearest integer cent.
- When an Order is created from a Cart with a coupon, the Order object stores both the original total and the discount applied.
- Calling apply_coupon again replaces any existing coupon on the cart.
- The Order.total_cents must be the final amount the customer pays (subtotal minus discount).

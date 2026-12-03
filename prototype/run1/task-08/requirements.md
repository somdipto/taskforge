# Implement Customer Loyalty Points Accrual and Redemption

Add a loyalty points system where customers earn points based on completed order totals and can redeem accumulated points for discounts in their shopping cart.

## Requirements
- Create a LoyaltyAccount class to manage customer points balance, tracking points earned and spent.
- Define a conversion rule where points are earned based on order subtotal (e.g., 1 point per 100 cents spent) and redeemed at a fixed monetary value (e.g., 1 point = 1 cent discount).
- Update the Cart class to allow applying loyalty points, ensuring the discount does not exceed the cart subtotal or the available points balance.
- Update the Order lifecycle or checkout process to deduct redeemed points from the customer's account and credit newly earned points upon order placement or completion.

## Acceptance criteria
- LoyaltyAccount correctly tracks and updates points balances without allowing negative balances.
- Cart correctly applies points as a monetary discount and validates that the requested redemption amount is valid.
- Placing an order successfully consumes the redeemed points from the user account.
- Comprehensive unit tests verify point accrual, cart redemption calculations, and error handling for invalid point quantities.

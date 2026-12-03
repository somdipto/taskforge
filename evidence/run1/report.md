# taskforge evidence report

Codebase under test: `fixtures/shop`

- Tasks generated: **10**
- Validated discriminating (tests fail on base, pass on reference solution): **10/10**
- Total generated test functions: **64**
- Distinct categories: 10
- Files touched across tasks: `shop/cart.py`, `shop/catalog.py`, `shop/inventory.py`, `shop/loyalty.py`, `shop/orders.py`, `shop/pricing.py`, `tests/test_cart.py`, `tests/test_loyalty.py`

| # | Task | Category | Difficulty | Tests | Base run | Solution run |
|---|---|---|---|---|---|---|
| task-00 | Implement Coupon Discounts for Carts and Orders | Pricing & Discounts | medium | 8 | 7 failed, 3 passed in 0.02s | 10 passed in 0.01s |
| task-01 | Automatic Inventory Reservation and Release during Order Lifecycle | inventory and stock edge cases | medium | 7 | 6 failed, 3 passed in 0.02s | 9 passed in 0.02s |
| task-02 | Order Cancellation with Reason and Inventory Restocking | order lifecycle | medium | 5 | 4 failed, 3 passed in 0.01s | 7 passed in 0.01s |
| task-03 | Implement Maximum Item Quantity and Cart Capacity Limits | cart behaviour and limits | easy | 7 | 5 failed, 4 passed in 0.01s | 13 passed in 0.02s |
| task-04 | Implement Price Range Filtering and Sorting for Catalog Search | catalog search and filtering | medium | 10 | 8 failed, 4 passed in 0.02s | 12 passed in 0.01s |
| task-05 | Item-Level Tax Calculations and Category-Based Tax Rates | tax and invoice calculations | medium | 4 | 3 failed, 3 passed in 0.01s | 6 passed in 0.02s |
| task-06 | Implement Tiered Shipping Cost Calculation for Carts and Orders | Shipping and Pricing | medium | 6 | 1 error in 0.07s | 8 passed in 0.02s |
| task-07 | Implement Item Return and Refund Processing for Delivered Orders | refund and return flows | medium | 6 | 5 failed, 3 passed in 0.02s | 8 passed in 0.01s |
| task-08 | Implement Customer Loyalty Points Accrual and Redemption | loyalty points | medium | 5 | 1 error in 0.07s | 7 passed in 0.01s |
| task-09 | Implement Product Bundles with Special Pricing in Catalog and Cart | Bundles and Multi-Item Offers | medium | 6 | 1 error in 0.09s | 8 passed in 0.02s |

Each task directory contains `task.json`, `requirements.md`, `solution.json` (reference implementation), `tests.json` (generated pytest suite) and `validation.json` (both execution runs).

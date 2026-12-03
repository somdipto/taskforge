# Implement Price Range Filtering and Sorting for Catalog Search

Enhance the Catalog module to support filtering products by price ranges (minimum and maximum price in cents) and sorting results by price or product name.

## Requirements
- Add optional `min_price_cents` and `max_price_cents` parameters to the Catalog's search and by_category methods.
- Add an optional `sort_by` parameter supporting 'price_asc', 'price_desc', and 'name' to order the resulting product list.
- Ensure that negative price bounds or invalid sort options raise a ValueError.
- Maintain existing filtering behaviors such as excluding inactive products.

## Acceptance criteria
- Filtering with min_price_cents and/or max_price_cents correctly excludes products outside the specified price boundary.
- Sorting with 'price_asc' returns products ordered from cheapest to most expensive.
- Sorting with 'price_desc' returns products ordered from most expensive to cheapest.
- Sorting with 'name' returns products ordered alphabetically by their name.
- Passing an unsupported sort key or negative price limits raises a ValueError.

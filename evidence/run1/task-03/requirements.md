# Implement Maximum Item Quantity and Cart Capacity Limits

Allow configuring maximum quantity limits per individual SKU and a maximum total number of distinct items in a shopping cart to prevent abuse or hoarding.

## Requirements
- Add optional max_qty_per_item and max_distinct_items parameters to the Cart constructor, defaulting to None (unlimited).
- Raise a ValueError if adding or updating a line item causes its quantity to exceed max_qty_per_item.
- Raise a ValueError if adding a new distinct SKU causes the number of distinct items in the cart to exceed max_distinct_items.
- Ensure existing cart operations and behavior remain fully functional when limits are not configured.

## Acceptance criteria
- Cart initialization accepts max_qty_per_item and max_distinct_items constraints.
- Adding quantities exceeding max_qty_per_item via add() or set_qty() raises a ValueError.
- Adding a new distinct SKU when the distinct item count equals max_distinct_items raises a ValueError.
- Unit tests cover normal operations, limit violations, and edge cases.

# Implement Item Return and Refund Processing for Delivered Orders

Allow customers to return items from successfully delivered orders, ensuring proper validation against original quantities, tracking return states, and restocking the inventory.

## Requirements
- Add a restock method to the Inventory class to safely increase stock quantities.
- Add a return_items method to the Order class that accepts a dictionary of SKUs and quantities to return alongside an Inventory instance.
- Validate that orders must be in 'delivered' status before processing any returns.
- Ensure returned quantities for any SKU do not exceed the originally purchased quantity.

## Acceptance criteria
- Calling return_items on a delivered order correctly increases inventory stock levels for the returned items.
- A ValueError is raised if an attempt is made to return items for an order whose status is not 'delivered'.
- A ValueError is raised if a returned quantity exceeds the original purchase quantity for any SKU.

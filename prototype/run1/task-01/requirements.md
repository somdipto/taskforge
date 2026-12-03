# Automatic Inventory Reservation and Release during Order Lifecycle

Integrate the inventory tracking system with the order lifecycle so that placing an order reserves the required stock, cancelling an order releases the reservation, and paying for an order commits the stock permanently.

## Requirements
- Modify Order.__init__ to accept an Inventory instance and reserve the exact quantities of each cart item upon creation.
- Raise a ValueError during order creation if any cart item lacks sufficient available inventory.
- Update Order.transition to automatically release reserved stock when an order status changes to cancelled.
- Update Order.transition to automatically commit reserved stock when an order status changes to paid.

## Acceptance criteria
- Attempting to create an order with insufficient stock raises a ValueError and leaves inventory unreserved.
- Creating a valid order successfully reserves the items, reducing the available inventory count.
- Transitioning an order status to 'cancelled' frees up the reserved stock, making it available again.
- Transitioning an order status to 'paid' commits the stock, reducing the on-hand stock level permanently.

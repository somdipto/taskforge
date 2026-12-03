# Order Cancellation with Reason and Inventory Restocking

Extend the order cancellation lifecycle to accept a cancellation reason, record it on the order object, and automatically restore or release inventory items when an order is cancelled.

## Requirements
- Update the order transition mechanism to allow passing an optional cancellation reason when moving an order to the 'cancelled' state.
- Store the cancellation reason attribute on the Order instance.
- Integrate inventory management so that cancelling an order automatically releases or restores the stock for all line items contained in the order.

## Acceptance criteria
- Calling transition('cancelled', reason='...') successfully updates the order status and saves the reason attribute.
- Cancelling an order properly interacts with an Inventory instance to release any reserved or committed stock back to availability.
- Attempting invalid transitions or unhandled states raises appropriate exceptions.

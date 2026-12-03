# Implement Product Bundles with Special Pricing in Catalog and Cart

Allow merchants to define product bundles consisting of multiple SKUs with a discounted package price, and enable customers to add these bundles to their cart with correct subtotal calculations.

## Requirements
- Create a Bundle definition in catalog.py containing a bundle SKU, name, component items (list of SKU and quantity pairs), and a fixed bundle price in cents.
- Add bundle management methods to the Catalog class for adding and retrieving bundles.
- Update the Cart class to support adding bundles, calculating their line totals based on the bundle price, and including them in the cart subtotal.

## Acceptance criteria
- A customer can add a bundle to the cart using the bundle SKU.
- The cart correctly calculates the line item total for a bundle based on its bundle price rather than summing individual component prices.
- Attempting to add a bundle with non-existent or inactive component SKUs raises an error.
- Cart length and subtotal correctly account for added bundles alongside regular items.

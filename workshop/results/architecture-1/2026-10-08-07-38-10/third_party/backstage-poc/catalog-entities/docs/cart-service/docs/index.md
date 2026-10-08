# cart-service

Shopping cart and checkout orchestration for the demo ecommerce platform.

## Role

- Owns cart state and checkout flow for a tenant.
- Consumes inventory reservations via `cart-service-TO-inventory-service`.
- Reads product facts from `products-gold-topic` and depends on `orders-events-topic`.

## Medallion

Annotated as **gold** in the architecture-coordinates demo (`demo.example.com/medallion-layer`).

## See also

Catalog entity: `Component:cart-service.yaml` in this POC.

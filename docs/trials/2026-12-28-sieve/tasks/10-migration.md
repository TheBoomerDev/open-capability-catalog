PostgreSQL 14. Table orders: 180 million rows, 400 writes a second. The service is deployed by replacing instances one by one, so for some minutes the old and the new version run at once. My colleague's migration, which our tool runs inside one transaction:

```sql
ALTER TABLE orders RENAME COLUMN addr TO shipping_address;
ALTER TABLE orders ADD COLUMN channel text;
UPDATE orders SET channel = 'web';
ALTER TABLE orders ALTER COLUMN channel SET NOT NULL;
CREATE INDEX idx_orders_channel ON orders (channel, created_at);
```

Can it go to production tonight without stopping the service? If not, give the exact steps.

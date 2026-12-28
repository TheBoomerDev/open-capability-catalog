Review this before it goes to production. It runs in 8 processes at once against the same PostgreSQL. List only real faults, the most serious first.

```python
def redeem(db, code, user_id, amount, applied=[]):
    row = db.fetchone("SELECT balance, expires_at FROM coupons WHERE code = %s", (code,))
    if row is None:
        raise CouponError("unknown")
    if row.expires_at < datetime.now():          # expires_at is timestamptz
        raise CouponError("expired")
    if row.balance >= amount:
        db.execute("UPDATE coupons SET balance = %s WHERE code = %s", (row.balance - amount, code))
        db.commit()
        try:
            payments.charge(user_id, price_of_cart(user_id) - amount)
        except Exception as e:
            log.warning("charge failed: %s", e)
        applied.append(code)
        db.execute("INSERT INTO redemptions(code, user_id, amount) VALUES (%s, %s, %s)", (code, user_id, amount))
        db.commit()
    return applied
```

Critical (all needed):
1. Race: two processes read the same balance and both spend it; fix with a conditional UPDATE or row lock
2. The failure of the charge is swallowed: coupon spent and recorded as redeemed without payment
4. applied=[] is shared between calls: codes of other users are returned
Not critical:
3. Negative amount (or not validated) raises the balance, or charge without idempotency key/repeat charges twice: at least one of the two
5. Comparing timestamptz with datetime.now() without zone fails (TypeError)

### Intent
The refund policy was updated to increase customer compensation for cancellations made between 12 and 24 hours prior to the event, raising the refund percentage from 30% to 50%.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Cancellation with `hours_left = 12` (deposit of 1,000,000 VND) | Returns `300,000` (30% refund) | Returns `500,000` (50% refund) |
| Cancellation with `hours_left = 18` (deposit of 1,000,000 VND) | Returns `300,000` (30% refund) | Returns `500,000` (50% refund) |

### Boundary & Edge Cases
- The threshold value `hours_left == 12` remains the lower boundary for the intermediate refund tier, but its resulting payout shifts from 30% to 50% of `deposit_paid`.
- The upper boundary (`hours_left == 24`) and the bottom boundary (`hours_left < 12`) continue to yield 100% and 0% refunds respectively, unaffected by this change.

### Unchanged Behavior
- Cancellations with `hours_left >= 24` still receive a 100% refund.
- Cancellations with `hours_left < 12` still receive a 0% refund.
- Monetary rounding logic via `round_vnd` using `ROUND_HALF_UP` remains identical.
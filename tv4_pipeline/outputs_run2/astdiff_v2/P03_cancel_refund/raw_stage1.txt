### Intent
The refund policy was updated to be more generous for cancellations made between 12 and 24 hours before the scheduled time, increasing the refund percentage from 30% to 50%.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `calc_refund(deposit_paid=100_000, hours_left=15)` | Returns `30_000` (30% refund) | Returns `50_000` (50% refund) |
| `calc_refund(deposit_paid=200_000, hours_left=12)` | Returns `60_000` (30% refund) | Returns `100_000` (50% refund) |

### Boundary & Edge Cases
- **Threshold `hours_left == 12`**: This boundary value now yields a `50%` refund instead of the previous `30%` refund.
- **Threshold `hours_left < 12`**: Any cancellation attempted with less than 12 hours remaining still strictly yields a `0%` refund (`0`).
- **Threshold `hours_left >= 24`**: Cancellations at or above 24 hours still strictly yield a `100%` refund, unaffected by this change.

### Unchanged Behavior
- The core math formula (`round_vnd(Decimal(deposit_paid) * refund_percent(hours_left) / 100)`) and rounding logic (`ROUND_HALF_UP` to 1 VND) remain completely unchanged.
- The boundary condition for full refunds (`hours_left >= 24`) and zero refunds (`hours_left < 12` assuming the 12-hour check fails) operate on the same relational operator thresholds (`>=`).
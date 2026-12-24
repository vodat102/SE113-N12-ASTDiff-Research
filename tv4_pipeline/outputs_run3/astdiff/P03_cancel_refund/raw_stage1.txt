### Intent
The refund percentage for cancellations occurring between 12 and 24 hours before the scheduled time has been increased from 30% to 50% to provide a more generous refund tier for customers.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `calc_refund(100000, 15)` (15 hours left) | Returns `30000` (30% refund) | Returns `50000` (50% refund) |
| `calc_refund(200000, 12)` (Exactly 12 hours left) | Returns `60000` (30% refund) | Returns `100000` (50% refund) |

### Boundary & Edge Cases
- For `hours_left` strictly in the range `[12, 24)`, the calculated refund scales up from 30% to 50% of the `deposit_paid`.
- The exact boundary condition at `hours_left == 12` now correctly triggers the 50% refund tier instead of the legacy 30% tier.

### Unchanged Behavior
- Cancellations with `hours_left >= 24` continue to receive a full 100% refund.
- Cancellations with `hours_left < 12` continue to receive a 0% refund (no refund).
- The rounding logic (`round_vnd` using `ROUND_HALF_UP`) applied to the final calculated amount remains completely unaffected.
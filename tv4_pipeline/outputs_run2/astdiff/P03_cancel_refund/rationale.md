### Intent
The refund policy was updated to increase the refund percentage for cancellations made between 12 and 24 hours before the scheduled time. This satisfies a business requirement to offer a more generous partial refund tier (50% instead of 30%).

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `deposit_paid = 1000, hours_left = 15` | Returns `300` (30% refund) | Returns `500` (50% refund) |
| `deposit_paid = 1000, hours_left = 12` | Returns `300` (30% refund) | Returns `500` (50% refund) |

### Boundary & Edge Cases
- `hours_left = 12`: The refund rate at this exact threshold shifted from the lower tier (`30%`) to the upgraded tier (`50%`).

### Unchanged Behavior
- Cancellations with `hours_left >= 24` continue to receive a full `100%` refund.
- Cancellations with `hours_left < 12` continue to receive a `0%` refund.
- Currency rounding via `round_vnd` (`ROUND_HALF_UP` to the nearest integer) applies identically to the newly computed amount.
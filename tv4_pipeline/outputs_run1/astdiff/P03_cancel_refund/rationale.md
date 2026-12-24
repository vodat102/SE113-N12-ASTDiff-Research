### Intent
The cancellation refund policy for intermediate notice periods is updated to be more generous, increasing the refund percentage from 30% to 50% for cancellations made between 12 and 24 hours in advance. This satisfies a business requirement to improve customer satisfaction for mid-window cancellations.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `deposit_paid=100000`, `hours_left=15` | Returns `30000` (30% refund) | Returns `50000` (50% refund) |
| `deposit_paid=200000`, `hours_left=12` | Returns `60000` (30% refund) | Returns `100000` (50% refund) |

### Boundary & Edge Cases
- **12 hours (`hours_left=12`)**: The boundary condition now correctly transitions to the 50% refund tier instead of the old 30% tier.

### Unchanged Behavior
- Cancellations with 24 hours or more remaining (`hours_left >= 24`) continue to receive a full 100% refund.
- Cancellations with fewer than 12 hours remaining (`hours_left < 12`) continue to receive a 0% refund.
- The rounding logic (`round_vnd` using `ROUND_HALF_UP`) applied to the final calculated amount remains unchanged.
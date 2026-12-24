### Intent
The refund policy was updated to be more generous for cancellations made between 12 and 24 hours before the event, increasing the refund percentage from 30% to 50%.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Cancellation with `hours_left = 15`, `deposit_paid = 1,000,000` | Returns `300,000` (30% tier) | Returns `500,000` (50% tier) |
| Cancellation with `hours_left = 12`, `deposit_paid = 1,000,000` | Returns `300,000` (30% tier) | Returns `500,000` (50% tier) |

### Boundary & Edge Cases
- The relational operators (`>= 24` and `>= 12`) remain unchanged, meaning the exact threshold points where the refund tiers trigger are identical.
- The critical behavioral shift occurs exclusively within the `12 <= hours_left < 24` input window, where users now receive a 50% refund instead of 30%.

### Unchanged Behavior
- Cancellations with `hours_left >= 24` still correctly receive a 100% refund.
- Cancellations with `hours_left < 12` still correctly receive a 0% refund.
- The rounding logic (`round_vnd` using `ROUND_HALF_UP`) and input handling via `Decimal` remain completely unaffected.
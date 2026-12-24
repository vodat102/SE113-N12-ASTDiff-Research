### Intent
The logic was updated to properly handle overpayments by introducing a refund mechanism instead of treating them as zero balance. This satisfies the requirement to issue a refund when the deposit paid exceeds the total amount due.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `total=100, deposit_paid=150` | Returns `("NONE", 0)` | Returns `("REFUND", 50)` |
| `total=100, deposit_paid=100` | Returns `("NONE", 0)` | Returns `("NONE", 0)` |
| `total=150, deposit_paid=100` | Returns `("CHARGE", 50)` | Returns `("CHARGE", 50)` |

### Boundary & Edge Cases
- `amount_due < 0` (where `deposit_paid > total`): Newly triggers the `elif` branch, returning a positive refund magnitude (`-amount_due`).

### Unchanged Behavior
- Exact matches where `total == deposit_paid` (resulting in `amount_due == 0`) continue to return `("NONE", 0)`.
- Underpayments where `deposit_paid < total` (resulting in `amount_due > 0`) continue to return `("CHARGE", amount_due)`.
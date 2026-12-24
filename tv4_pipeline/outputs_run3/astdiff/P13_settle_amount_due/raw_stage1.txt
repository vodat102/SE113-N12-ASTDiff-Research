### Intent
The logic was updated to properly handle overpayments by introducing a refund mechanism instead of treating them as zero balance. This satisfies the requirement to issue a refund when the deposit paid exceeds the total amount due.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `total = 100, deposit_paid = 150` (`amount_due = -50`) | Returns `("NONE", 0)` (or incorrectly treated as zero balance) | Returns `("REFUND", 50)` |
| `total = 100, deposit_paid = 100` (`amount_due = 0`) | Returns `("NONE", 0)` | Returns `("NONE", 0)` |

### Boundary & Edge Cases
- `amount_due < 0` (where `deposit_paid > total`): The newly inserted `elif` branch triggers, negating the negative amount and returning a `"REFUND"` tuple with the absolute difference.

### Unchanged Behavior
- When `total > deposit_paid` (`amount_due > 0`), the function continues to return `("CHARGE", amount_due)`.
- When `total == deposit_paid` (`amount_due == 0`), the function falls through the conditions and continues to return `("NONE", 0)`.
### Intent
The logic was updated to explicitly handle cases where a customer has overpaid (`amount_due < 0`), introducing a specific refund mechanism rather than treating overpayments generically or incorrectly.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `total = 100, deposit_paid = 150` (`amount_due = -50`) | Fell through to `return ("NONE", 0)` (or equivalent fallback) | Returns `("REFUND", 50)` |
| `total = 100, deposit_paid = 100` (`amount_due = 0`) | Returns `("NONE", 0)` | Returns `("NONE", 0)` |
| `total = 150, deposit_paid = 100` (`amount_due = 50`) | Returns `("CHARGE", 50)` | Returns `("CHARGE", 50)` |

### Boundary & Edge Cases
- **The Zero Boundary (`amount_due == 0`)**: Separates charges from refunds. It correctly bypasses both the `> 0` and `< 0` checks, falling through to `("NONE", 0)`.
- **Negative Boundary (`amount_due < 0`)**: The newly guarded region. Any floating-point or integer calculation resulting in a strictly negative number now triggers the `REFUND` branch, inverting the sign to return a positive refund value (`-amount_due`).

### Unchanged Behavior
- Exact balanced payments (`total == deposit_paid`, yielding `amount_due == 0`) continue to return `("NONE", 0)`.
- Underpaid balances (`total > deposit_paid`, yielding `amount_due > 0`) continue to return a `("CHARGE", amount_due)` tuple with the positive difference.
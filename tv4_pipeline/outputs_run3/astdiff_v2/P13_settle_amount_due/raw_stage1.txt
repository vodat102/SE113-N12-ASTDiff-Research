### Intent
The change adds explicit handling for negative balance scenarios (`amount_due < 0`), allowing the function to correctly identify and return a refund amount rather than falling through to a default "NONE" state.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `total = 50, deposit_paid = 100` (`amount_due = -50`) | Returned `("NONE", 0)` (fell through the positive check) | Returns `("REFUND", 50)` |
| `total = 100, deposit_paid = 100` (`amount_due = 0`) | Returns `("NONE", 0)` | Returns `("NONE", 0)` (unchanged) |
| `total = 100, deposit_paid = 50` (`amount_due = 50`) | Returns `("CHARGE", 50)` | Returns `("CHARGE", 50)` (unchanged) |

### Boundary & Edge Cases
- **Threshold `amount_due == 0`**: Serves as the strict boundary between charges (`> 0`), refunds (`< 0`), and zero balance (`== 0`). 
- **Negative inputs**: Any input combination where `deposit_paid > total` now correctly routes to the `REFUND` branch instead of evaluating as `NONE`.

### Unchanged Behavior
- Positive balances where `total > deposit_paid` (`amount_due > 0`) continue to return `("CHARGE", amount_due)`.
- Balanced accounts where `total == deposit_paid` (`amount_due == 0`) continue to return `("NONE", 0)`.
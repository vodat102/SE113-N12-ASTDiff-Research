### Intent
The code change introduces explicit handling for negative balance amounts by adding a refund branch, ensuring that overpayments are correctly identified and categorized instead of falling through to a zero-balance outcome. This satisfies the business requirement to issue refunds when a deposit exceeds the total cost.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `total = 50`, `deposit_paid = 100` (`amount_due = -50`) | Returned `("NONE", 0)` (due to falling through the unhandled negative branch) | Returns `("REFUND", 50)` |
| `total = 100`, `deposit_paid = 50` (`amount_due = 50`) | Returns `("CHARGE", 50)` | Returns `("CHARGE", 50)` |
| `total = 50`, `deposit_paid = 50` (`amount_due = 0`) | Returns `("NONE", 0)` | Returns `("NONE", 0)` |

### Boundary & Edge Cases
- **Negative `amount_due` (`total < deposit_paid`)**: The boundary at `amount_due < 0` now triggers the new `("REFUND", -amount_due)` tuple instead of treating the balance as zero.

### Unchanged Behavior
- Positive balances (`amount_due > 0`) continue to correctly return `("CHARGE", amount_due)`.
- Zero balances (`amount_due == 0`) continue to correctly return `("NONE", 0)`.
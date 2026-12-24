### Intent
The logic was updated to explicitly handle cases where the deposit paid exceeds the total amount, enabling the issuance of refunds instead of treating negative amounts due as a zero-balance state.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `total=50, deposit_paid=100` (`amount_due = -50`) | Returned `("NONE", 0)` (fell through the zero/negative check) | Returns `("REFUND", 50)` |
| `total=100, deposit_paid=100` (`amount_due = 0`) | Returns `("NONE", 0)` | Returns `("NONE", 0)` |
| `total=100, deposit_paid=60` (`amount_due = 40`) | Returns `("CHARGE", 40)` | Returns `("CHARGE", 40)` |

### Boundary & Edge Cases
- **`amount_due < 0` (The New Guard):** Previously, any `amount_due <= 0` fell through to the final return statement `("NONE", 0)`. The introduction of the `elif amount_due < 0:` branch shifts the strict boundary to `amount_due < 0`, capturing all negative values and routing them to the `REFUND` tuple with a positive absolute magnitude (`-amount_due`).
- **`amount_due == 0` (The Exact Zero Boundary):** Remains the strict separator between charges and refunds. When `total == deposit_paid`, `amount_due` is `0`, which bypasses both the `if` and `elif` guards to hit the default `("NONE", 0)` return.

### Unchanged Behavior
- Positive balances (`amount_due > 0`) continue to correctly return `("CHARGE", amount_due)`.
- Exactly balanced amounts (`amount_due == 0`) continue to correctly return `("NONE", 0)`.
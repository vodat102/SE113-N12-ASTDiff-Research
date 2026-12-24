### Intent
The change adds an optional maximum cap (`max_discount`) for percentage-based vouchers, satisfying a business requirement to limit percentage discounts from exceeding a specified threshold while preserving existing fixed-value and fallback behaviors.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `room_charge=100000`, `kind="PERCENT"`, `value=20`, `max_discount=15000` | Returns `20000` (20% of 100,000) | Returns `15000` (capped by `max_discount`) |
| `room_charge=100000`, `kind="PERCENT"`, `value=10`, `max_discount=15000` | Returns `10000` (10% of 100,000) | Returns `10000` (below `max_discount`, unconstrained) |
| `room_charge=100000`, `kind="PERCENT"`, `value=20`, `max_discount=None` | Returns `20000` | Returns `20000` (`max_discount` is `None`, guard skipped) |
| `room_charge=100000`, `kind="FIXED"`, `value=25000`, `max_discount=15000` | Returns `25000` (FIXED ignores `max_discount`) | Returns `25000` (FIXED still ignores `max_discount`) |

### Boundary & Edge Cases
- **`max_discount` threshold intersection (`d == max_discount`)**: When the calculated percentage discount exactly equals `max_discount`, `min(d, max_discount)` evaluates to that exact value, maintaining identical behavior.
- **`max_discount` absence (`max_discount=None`)**: The `is not None` guard evaluates to `False`, bypassing the cap entirely and falling back to the raw percentage discount calculation.
- **Kind divergence**: Non-PERCENT kinds (e.g., `"FIXED"`) completely bypass the `if kind == "PERCENT"` block and therefore never evaluate the `max_discount` cap.

### Unchanged Behavior
- Fixed-kind vouchers (`kind != "PERCENT"`) ignore the `max_discount` parameter entirely.
- The final global safety constraint (`min(d, room_charge)`) still applies to ensure that no voucher discount (whether percentage or fixed, capped or uncapped) ever exceeds the total room charge (BR-43).
- Rounding behavior via `round_vnd` using `ROUND_HALF_UP` remains identical for percentage calculations.
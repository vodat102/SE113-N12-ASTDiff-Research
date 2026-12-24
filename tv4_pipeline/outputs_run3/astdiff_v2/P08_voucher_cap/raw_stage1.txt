### Intent
The change introduces an optional upper bound check (`max_discount`) specifically for percentage-based vouchers. This ensures that calculated percentage discounts do not exceed a predefined maximum threshold before being bounded by the room charge.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `room_charge=100000`, `kind="PERCENT"`, `value=20`, `max_discount=10000` | Returns `20000` (20% of 100,000) | Returns `10000` (capped by `max_discount`) |
| `room_charge=100000`, `kind="PERCENT"`, `value=5`, `max_discount=10000` | Returns `5000` (5% of 100,000) | Returns `5000` (`max_discount` is not exceeded) |
| `room_charge=100000`, `kind="FIXED"`, `value=20000`, `max_discount=10000` | Returns `20000` (ignores `max_discount` for non-PERCENT) | Returns `20000` (unchanged, `max_discount` only applies to PERCENT) |

### Boundary & Edge Cases
- **`max_discount` activation boundary**: When calculated discount $d$ equals `max_discount`, both versions return the same value. When $d > \text{max\_discount}$ and `kind == "PERCENT"`, the NEW version strictly clamps the output to `max_discount` (prior to the final room charge cap).
- **`max_discount=None`**: When `max_discount` is omitted or explicitly `None`, the guard `if max_discount is not None:` evaluates to `False`, preserving the exact legacy behavior where only the final `room_charge` cap applies.
- **Non-PERCENT types**: For any `kind` other than `"PERCENT"` (e.g., `"FIXED"`), the `max_discount` parameter is completely ignored by the new guard branch, leaving behavior identical to OLD.

### Unchanged Behavior
- Fixed-amount vouchers (`kind != "PERCENT"`) continue to bypass the `max_discount` check entirely.
- The final safety invariant (BR-43: discount can never exceed `room_charge`) remains intact as the final return statement (`min(d, room_charge)`).
- Rounding behavior via `round_vnd` for percentage calculations remains completely unaffected.
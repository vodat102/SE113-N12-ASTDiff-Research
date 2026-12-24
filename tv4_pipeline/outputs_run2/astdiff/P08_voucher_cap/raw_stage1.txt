### Intent
The logic was updated to enforce an optional upper limit (`max_discount`) specifically for percentage-based vouchers. This satisfies the requirement to cap percentage discounts independently of the room charge, while preserving existing behavior for fixed-value vouchers.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `room_charge=100000`, `kind="PERCENT"`, `value=20`, `max_discount=15000` | Returns `20000` (20% of room charge) | Returns `15000` (capped by `max_discount`) |
| `room_charge=100000`, `kind="PERCENT"`, `value=10`, `max_discount=15000` | Returns `10000` (10% of room charge) | Returns `10000` (below `max_discount`, remains unchanged) |
| `room_charge=100000`, `kind="FIXED"`, `value=20000`, `max_discount=15000` | Returns `20000` (fixed discount ignores `max_discount`) | Returns `20000` (fixed discount still ignores `max_discount`) |

### Boundary & Edge Cases
- **`max_discount` is `None`:** The boundary condition where no cap is provided bypasses the new check entirely, behaving identically to the old implementation.
- **`max_discount` greater than calculated discount:** The calculated percentage discount remains lower than the cap, making the `min(d, max_discount)` operation a no-op.
- **`max_discount` less than calculated discount:** The discount is actively truncated to exactly `max_discount` before the final `min(d, room_charge)` check runs.

### Unchanged Behavior
- Fixed-value vouchers (`kind != "PERCENT"`) completely ignore the `max_discount` parameter, returning the raw `value`.
- The final safeguard (`min(d, room_charge)`) ensuring that any discount can never exceed the total `room_charge` (BR-43) remains intact and executes last.
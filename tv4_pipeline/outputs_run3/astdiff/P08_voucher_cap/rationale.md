### Intent
The logic was updated to enforce a maximum monetary limit (`max_discount`) for percentage-based vouchers. This satisfies a business rule requiring percentage discounts to be capped at a specified ceiling.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `room_charge=200000`, `kind="PERCENT"`, `value=20`, `max_discount=30000` | Returns `40000` (calculated percentage without cap) | Returns `30000` (capped by `max_discount`) |
| `room_charge=200000`, `kind="PERCENT"`, `value=10`, `max_discount=30000` | Returns `20000` (calculated percentage) | Returns `20000` (remains below `max_discount`) |

### Boundary & Edge Cases
- When `max_discount` is provided and the calculated percentage discount exceeds it, the discount is strictly limited to `max_discount` (prior to the final room-charge cap check).
- When `max_discount` is `None`, the percentage discount passes through without an intermediate ceiling check.

### Unchanged Behavior
- Fixed amount vouchers (`kind != "PERCENT"`) continue to return the raw `value` unmodified by `max_discount`.
- The final safety guard ensuring the discount never exceeds the `room_charge` (`min(d, room_charge)`) remains fully active for all voucher types.
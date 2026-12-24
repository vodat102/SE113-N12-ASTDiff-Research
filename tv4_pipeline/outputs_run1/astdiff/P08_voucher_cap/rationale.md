### Intent
The code change introduces a maximum discount cap for percentage-based vouchers (`PERCENT`), satisfying a requirement to limit percentage discounts when a `max_discount` threshold is provided.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `room_charge=1000000`, `kind="PERCENT"`, `value=20`, `max_discount=100000` | Returns `200000` (20% of room charge) | Returns `100000` (capped by `max_discount`) |
| `room_charge=1000000`, `kind="PERCENT"`, `value=5`, `max_discount=100000` | Returns `50000` (5% of room charge) | Returns `50000` (below `max_discount`, remains unchanged) |
| `room_charge=1000000`, `kind="FIXED"`, `value=200000`, `max_discount=100000` | Returns `200000` (ignores `max_discount` for non-PERCENT) | Returns `200000` (ignores `max_discount` for non-PERCENT) |

### Boundary & Edge Cases
- `max_discount=None`: The new `if` condition evaluates to `false`, leaving percentage discount calculation unaffected.
- `d == max_discount`: The `min(d, max_discount)` handles equality correctly without altering the resulting discount.

### Unchanged Behavior
- Non-percentage (`kind != "PERCENT"`) vouchers continue to use the flat `value` directly, ignoring `max_discount`.
- The final safety check (`min(d, room_charge)` ensuring the discount never exceeds the room charge) remains active for all voucher kinds.
- Rounding behavior via `round_vnd` for percentage calculations remains intact.
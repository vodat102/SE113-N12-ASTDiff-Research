### Intent
The change introduces an upper bound check (`max_discount`) specifically for percentage-based vouchers, ensuring that calculated percentage discounts do not exceed a predefined threshold while keeping the final safeguard against exceeding the total room charge intact.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `room_charge=1000000`, `kind='PERCENT'`, `value=20`, `max_discount=150000` | Returns `200000` (20% of room charge) | Returns `150000` (capped by `max_discount`) |
| `room_charge=1000000`, `kind='PERCENT'`, `value=10`, `max_discount=150000` | Returns `100000` (10% of room charge) | Returns `100000` (below `max_discount`, unchanged) |
| `room_charge=1000000`, `kind='FIXED'`, `value=200000`, `max_discount=150000` | Returns `200000` (ignores `max_discount` for non-PERCENT kind) | Returns `200000` (ignores `max_discount` for non-PERCENT kind) |

### Boundary & Edge Cases
- **`max_discount` Threshold**: When the calculated percentage discount (`d`) is precisely equal to `max_discount`, the output remains identical to `d`. When `d > max_discount`, the output is strictly bounded to `max_discount`.
- **`max_discount=None`**: When `max_discount` is omitted or explicitly `None`, the new conditional block is bypassed, preserving the previous unbounded percentage calculation behavior.
- **Non-PERCENT kinds**: Fixed or other voucher kinds ignore `max_discount` entirely, as the new `if max_discount is not None:` check is strictly nested inside the `if kind == "PERCENT"` block.

### Unchanged Behavior
- Vouchers with `kind != "PERCENT"` (such as fixed value vouchers) ignore the `max_discount` parameter completely.
- The final safety clamp (`min(d, room_charge)`) remains active for all voucher types, ensuring the discount never exceeds the total room charge under any circumstance.
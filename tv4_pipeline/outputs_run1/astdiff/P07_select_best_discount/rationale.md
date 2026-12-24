### Intent
The comparison operator was changed from greater-than-or-equal (`>=`) to strictly greater-than (`>`) to prioritize the VIP discount over the voucher discount when both values are identical. This satisfies a business rule favoring VIP status in tie-breaker scenarios.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `vip_discount = 10`, `voucher_discount = 10` | Returns `("VOUCHER", 10)` | Returns `("VIP", 10)` |
| `vip_discount = 10`, `voucher_discount = 15` | Returns `("VOUCHER", 15)` | Returns `("VOUCHER", 15)` |
| `vip_discount = 15`, `voucher_discount = 10` | Returns `("VIP", 15)` | Returns `("VIP", 15)` |

### Boundary & Edge Cases
- When `voucher_discount == vip_discount` (exact tie), the conditional evaluates to `False` in the new version (whereas it was `True` previously), causing the function to fall through and return the `"VIP"` discount instead of the `"VOUCHER"` discount.

### Unchanged Behavior
- When `voucher_discount` is strictly greater than `vip_discount`, the function correctly returns the `"VOUCHER"` discount.
- When `vip_discount` is strictly greater than `voucher_discount`, the function correctly returns the `"VIP"` discount.
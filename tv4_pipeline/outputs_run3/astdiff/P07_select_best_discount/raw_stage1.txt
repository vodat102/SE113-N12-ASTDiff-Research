### Intent
The comparison operator for the discount selection logic was changed from greater-than-or-equal (`>=`) to strictly greater-than (`>`). This adjustment ensures that when both discounts are equal in value, the VIP discount takes precedence over the voucher.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `vip_discount = 10`, `voucher_discount = 10` | Returns `("VOUCHER", 10)` | Returns `("VIP", 10)` |
| `vip_discount = 10`, `voucher_discount = 15` | Returns `("VOUCHER", 15)` | Returns `("VOUCHER", 15)` |

### Boundary & Edge Cases
- When `vip_discount == voucher_discount`, the tie-breaking behavior shifts from favoring the `VOUCHER` to favoring the `VIP` discount.

### Unchanged Behavior
- When `voucher_discount` is strictly greater than `vip_discount`, the function correctly continues to select and return the `VOUCHER` discount.
- When `vip_discount` is strictly greater than `voucher_discount`, the function continues to select and return the `VIP` discount.
### Intent
The comparison operator in the discount selection logic was changed from greater-than-or-equal (`>=`) to strictly greater-than (`>`). This adjustment ensures that when the voucher discount and VIP discount are equal, the VIP discount is prioritized over the voucher.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `vip_discount = 10`, `voucher_discount = 10` (equal values) | Returns `("VOUCHER", 10)` | Returns `("VIP", 10)` |
| `vip_discount = 10`, `voucher_discount = 15` (voucher is strictly greater) | Returns `("VOUCHER", 15)` | Returns `("VOUCHER", 15)` |
| `vip_discount = 15`, `voucher_discount = 10` (VIP is strictly greater) | Returns `("VIP", 15)` | Returns `("VIP", 15)` |

### Boundary & Edge Cases
- **Tie-breaker behavior (`vip_discount == voucher_discount`)**: The decision boundary shifted from favoring the voucher on ties to favoring the VIP discount.

### Unchanged Behavior
- When `voucher_discount` is strictly greater than `vip_discount`, the function continues to correctly select and return the voucher.
- When `vip_discount` is strictly greater than `voucher_discount`, the function continues to correctly select and return the VIP discount.
- The return format (a tuple containing a string identifier and the numeric discount value) remains entirely unchanged.
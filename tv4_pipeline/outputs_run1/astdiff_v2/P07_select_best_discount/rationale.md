### Intent
The change modifies the tie-breaking logic when a voucher discount and a VIP discount are equal. By shifting the comparison from greater-than-or-equal (`>=`) to strictly greater-than (`>`), the function prioritizes the VIP discount when both discounts share the exact same value.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `vip_discount = 10`, `voucher_discount = 10` (Equal discounts) | Returns `("VOUCHER", 10)` | Returns `("VIP", 10)` |
| `vip_discount = 10`, `voucher_discount = 15` (Voucher strictly greater) | Returns `("VOUCHER", 15)` | Returns `("VOUCHER", 15)` |
| `vip_discount = 15`, `voucher_discount = 10` (VIP strictly greater) | Returns `("VIP", 15)` | Returns `("VIP", 15)` |

### Boundary & Edge Cases
- **Threshold Value (`vip_discount == voucher_discount`)**: The critical boundary is when both discount amounts are identical. Under the old implementation, equality triggered the `if` condition, favoring the voucher. Under the new implementation, equality fails the strict `>` condition and falls through to the `else` block, favoring the VIP discount.

### Unchanged Behavior
- When `voucher_discount` is strictly greater than `vip_discount`, the function continues to select and return the voucher discount.
- When `vip_discount` is strictly greater than `voucher_discount`, the function continues to select and return the VIP discount.
- The return signature and data types remain identical (`Tuple[str, float/int]`).
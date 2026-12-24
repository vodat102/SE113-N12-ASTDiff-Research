### Intent
The change modifies the tie-breaking logic when a voucher discount and a VIP discount are of equal value. By switching from `>=` to `>`, the function now favors the VIP discount in the event of a tie, whereas the old implementation favored the voucher.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `vip_discount = 10`, `voucher_discount = 10` (Equal discounts) | Returns `("VOUCHER", 10)` | Returns `("VIP", 10)` |
| `vip_discount = 10`, `voucher_discount = 15` (Voucher strictly greater) | Returns `("VOUCHER", 15)` | Returns `("VOUCHER", 15)` |
| `vip_discount = 15`, `voucher_discount = 10` (VIP strictly greater) | Returns `("VIP", 15)` | Returns `("VIP", 15)` |

### Boundary & Edge Cases
- **Threshold Value (`vip_discount == voucher_discount`)**: The critical behavioral boundary occurs when both discount amounts are identical. Previously, `voucher_discount >= vip_discount` evaluated to `True` for ties, routing the execution to the voucher branch. Now, `voucher_discount > vip_discount` evaluates to `False` for ties, causing the function to fall through and return the VIP discount instead.

### Unchanged Behavior
- When `voucher_discount` is strictly greater than `vip_discount`, the new version continues to select and return the voucher discount (`("VOUCHER", voucher_discount)`).
- When `vip_discount` is strictly greater than `voucher_discount`, the function continues to select and return the VIP discount (`("VIP", vip_discount)`).